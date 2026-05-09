#!/bin/bash

# Script to create .env file from .env.example

if [ -f .env ]; then
    echo ".env file already exists. Aborting."
    exit 1
fi

cp .env.example .env
echo ".env file created from .env.example"
echo "Please edit .env and add your actual credentials"
