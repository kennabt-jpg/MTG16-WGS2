#!/bin/bash

# Setup script for whole genome sequence alignment environment
# This script installs and configures all necessary tools for genomics analysis

set -e  # Exit on any error

echo "Setting up Whole Genome Sequence Alignment Environment..."

# Check if conda is installed
if ! command -v conda &> /dev/null; then
    echo "Error: Conda is not installed. Please install Miniconda or Anaconda first."
    echo "Download from: https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

# Initialize conda
echo "Initializing conda..."
conda init zsh

# Create the genomics environment
echo "Creating conda environment from genomics.yml..."
cd "$(dirname "$0")"
conda env create -f genomics.yml

echo "Environment created successfully!"
echo ""
echo "To activate the environment, run:"
echo "conda activate genomics"
echo ""
echo "To install additional tools, you can use:"
echo "conda install -c bioconda <tool_name>"
echo ""
echo "For GATK installation (requires Java), run after activating the environment:"
echo "conda install -c bioconda gatk4"
echo ""
echo "Setup complete! Your genomics environment is ready for whole genome sequence alignment."