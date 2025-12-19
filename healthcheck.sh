#!/bin/bash

# Web service healthcheck
curl -f http://localhost:5000 || exit 1
