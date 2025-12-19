import os
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file
from datetime import datetime
from sqlalchemy import func, extract
import csv
import io
import config
from database.db import get_session, init_db
from database.models import User, Expense, Category, Budget

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


@app.route('/')
def index():
    """Ana sayfa - Dashboard"""
    session = get_session()
    try:
        # İstatistikler
        current_month = datetime.now().month
        current_year = datetime.now().year

        # Toplam harcama (bu ay)
        total_spent = session.query(func.sum(Expense.amount)).filter(
            extract('month', Expense.date) == current_month,
            extract('year', Expense.date) == current_year
        ).scalar() or 0.0

        # Toplam bütçe
        total_budget = session.query(func.sum(Budget.monthly_limit)).filter(
            Budget.month == current_month,
            Budget.year == current_year
        ).scalar() or 0.0

        # Kategori bazlı istatistikler
        category_stats = []
        for category in session.query(Category).all():
            spent = session.query(func.sum(Expense.amount)).filter(
                Expense.category_id == category.id,
                extract('month', Expense.date) == current_month,
                extract('year', Expense.date) == current_year
            ).scalar() or 0.0

            budget = session.query(Budget).filter(
                Budget.category_id == category.id,
                Budget.month == current_month,
                Budget.year == current_year
            ).first()

            category_stats.append({
                'name': category.name,
                'spent': spent,
                'budget': budget.monthly_limit if budget else 0,
                'remaining': (budget.monthly_limit - spent) if budget else 0
            })

        # Son harcamalar
        recent_expenses = session.query(Expense).join(Category).order_by(
            Expense.date.desc()
        ).limit(10).all()

        return render_template('index.html',
                             total_spent=total_spent,
                             total_budget=total_budget,
                             category_stats=category_stats,
                             recent_expenses=recent_expenses,
                             current_month=datetime.now().strftime('%B %Y'))

    finally:
        session.close()


@app.route('/expenses')
def expenses():
    """Tüm harcamalar"""
    session = get_session()
    try:
        # Filtreler
        category_filter = request.args.get('category')
        month_filter = request.args.get('month')
        year_filter = request.args.get('year', datetime.now().year, type=int)

        # Query oluştur
        query = session.query(Expense).join(Category)

        if category_filter:
            query = query.filter(Category.name == category_filter)

        if month_filter:
            query = query.filter(extract('month', Expense.date) == int(month_filter))

        query = query.filter(extract('year', Expense.date) == year_filter)

        expenses_list = query.order_by(Expense.date.desc()).all()

        # Kategoriler
        categories = session.query(Category).all()

        return render_template('expenses.html',
                             expenses=expenses_list,
                             categories=categories,
                             selected_category=category_filter,
                             selected_month=month_filter,
                             selected_year=year_filter)

    finally:
        session.close()


@app.route('/expense/add', methods=['GET', 'POST'])
def add_expense():
    """Manuel harcama ekleme"""
    session = get_session()
    try:
        if request.method == 'POST':
            user_id = 1  # Şimdilik sabit kullanıcı
            category_id = request.form.get('category_id', type=int)
            amount = request.form.get('amount', type=float)
            description = request.form.get('description')
            location = request.form.get('location')
            date_str = request.form.get('date')

            expense_date = datetime.strptime(date_str, '%Y-%m-%d') if date_str else datetime.now()

            expense = Expense(
                user_id=user_id,
                category_id=category_id,
                amount=amount,
                description=description,
                location=location,
                date=expense_date
            )

            session.add(expense)
            session.commit()

            return redirect(url_for('expenses'))

        # GET - Form göster
        categories = session.query(Category).all()
        return render_template('add_expense.html', categories=categories)

    finally:
        session.close()


@app.route('/expense/edit/<int:expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    """Harcama düzenle"""
    session = get_session()
    try:
        expense = session.query(Expense).get(expense_id)

        if not expense:
            return redirect(url_for('expenses'))

        if request.method == 'POST':
            expense.category_id = request.form.get('category_id', type=int)
            expense.amount = request.form.get('amount', type=float)
            expense.description = request.form.get('description')
            expense.location = request.form.get('location')
            date_str = request.form.get('date')

            if date_str:
                expense.date = datetime.strptime(date_str, '%Y-%m-%d')

            session.commit()
            return redirect(url_for('expenses'))

        categories = session.query(Category).all()
        return render_template('edit_expense.html', expense=expense, categories=categories)

    finally:
        session.close()


@app.route('/expense/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    """Harcama sil"""
    session = get_session()
    try:
        expense = session.query(Expense).get(expense_id)
        if expense:
            session.delete(expense)
            session.commit()

        return redirect(url_for('expenses'))

    finally:
        session.close()


@app.route('/budgets')
def budgets():
    """Bütçe yönetimi"""
    session = get_session()
    try:
        current_month = datetime.now().month
        current_year = datetime.now().year

        budget_list = []
        for category in session.query(Category).all():
            budget = session.query(Budget).filter(
                Budget.category_id == category.id,
                Budget.month == current_month,
                Budget.year == current_year
            ).first()

            budget_list.append({
                'category': category,
                'budget': budget
            })

        return render_template('budgets.html',
                             budget_list=budget_list,
                             current_month=current_month,
                             current_year=current_year)

    finally:
        session.close()


@app.route('/budget/update', methods=['POST'])
def update_budget():
    """Bütçe güncelle"""
    session = get_session()
    try:
        category_id = request.form.get('category_id', type=int)
        monthly_limit = request.form.get('monthly_limit', type=float)
        month = request.form.get('month', type=int)
        year = request.form.get('year', type=int)

        user_id = 1  # Şimdilik sabit

        # Mevcut bütçeyi kontrol et
        budget = session.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.category_id == category_id,
            Budget.month == month,
            Budget.year == year
        ).first()

        if budget:
            budget.monthly_limit = monthly_limit
        else:
            budget = Budget(
                user_id=user_id,
                category_id=category_id,
                monthly_limit=monthly_limit,
                month=month,
                year=year
            )
            session.add(budget)

        session.commit()
        return redirect(url_for('budgets'))

    finally:
        session.close()


@app.route('/api/chart-data')
def chart_data():
    """Grafik verileri (JSON)"""
    session = get_session()
    try:
        current_month = datetime.now().month
        current_year = datetime.now().year

        data = {
            'labels': [],
            'spent': [],
            'budget': []
        }

        for category in session.query(Category).all():
            spent = session.query(func.sum(Expense.amount)).filter(
                Expense.category_id == category.id,
                extract('month', Expense.date) == current_month,
                extract('year', Expense.date) == current_year
            ).scalar() or 0.0

            budget = session.query(Budget).filter(
                Budget.category_id == category.id,
                Budget.month == current_month,
                Budget.year == current_year
            ).first()

            data['labels'].append(category.name)
            data['spent'].append(float(spent))
            data['budget'].append(float(budget.monthly_limit) if budget else 0)

        return jsonify(data)

    finally:
        session.close()


@app.route('/export/csv')
def export_csv():
    """CSV export"""
    session = get_session()
    try:
        month_filter = request.args.get('month', type=int)
        year_filter = request.args.get('year', datetime.now().year, type=int)

        query = session.query(Expense).join(Category)

        if month_filter:
            query = query.filter(extract('month', Expense.date) == month_filter)

        query = query.filter(extract('year', Expense.date) == year_filter)

        expenses = query.order_by(Expense.date.desc()).all()

        # CSV oluştur
        output = io.StringIO()
        writer = csv.writer(output)

        # Başlıklar
        writer.writerow(['Tarih', 'Kategori', 'Tutar (TL)', 'Yer', 'Açıklama'])

        # Veriler
        for expense in expenses:
            writer.writerow([
                expense.date.strftime('%d.%m.%Y'),
                expense.category.name,
                f"{expense.amount:.2f}",
                expense.location or '',
                expense.description or ''
            ])

        # Response
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8-sig')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'harcamalar_{year_filter}_{month_filter or "tum"}.csv'
        )

    finally:
        session.close()


def create_app():
    """Flask app factory"""
    init_db()
    return app


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=config.PORT, debug=True)
