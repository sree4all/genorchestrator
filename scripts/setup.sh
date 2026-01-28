#!/bin/bash

# Setup script for GenOrchestrator

set -e

echo "Setting up GenOrchestrator..."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Install development dependencies
pip install -e ".[dev]"

# Setup pre-commit hooks
if command -v pre-commit &> /dev/null; then
    echo "Setting up pre-commit hooks..."
    pre-commit install
fi

# Copy environment file
if [ ! -f ".env" ]; then
    echo "Copying env.example to .env..."
    cp env.example .env
    echo "Please update .env with your API keys and configuration"
fi

echo "Setup complete!"
echo "To activate the virtual environment, run: source venv/bin/activate"
