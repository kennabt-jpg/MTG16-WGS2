#!/usr/bin/env python3
"""
Variant Calling Pipeline using GATK best practices
"""

import os
import sys
import argparse
import subprocess
import logging
from pathlib import Path

def setup_logging(log_file=None):
    """Set up logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_file) if log_file else logging.NullHandler()
        ]
    )

def run_command(cmd, description=""):
    """Execute a shell command with error handling."""
    logging.info(f"Running: {description}")
    logging.info(f"Command: {cmd}")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode != 0:
        logging.error(f"Command failed: {cmd}")
        logging.error(f"Error: {result.stderr}")
        sys.exit(1)
    
    return result

def mark_duplicates(input_bam, output_dir, sample_name):
    """Mark duplicate reads using Picard."""
    output_bam = Path(output_dir) / f"{sample_name}.marked_duplicates.bam"
    metrics_file = Path(output_dir) / f"{sample_name}.duplicate_metrics.txt"
    
    cmd = f"""picard MarkDuplicates \\
        I={input_bam} \\
        O={output_bam} \\
        M={metrics_file} \\
        VALIDATION_STRINGENCY=LENIENT"""
    
    run_command(cmd, "Mark duplicates")
    
    # Index the output BAM
    cmd = f"samtools index {output_bam}"
    run_command(cmd, "Index marked duplicates BAM")
    
    return output_bam

def call_variants_freebayes(input_bam, reference, output_dir, sample_name):
    """Call variants using FreeBayes."""
    output_vcf = Path(output_dir) / f"{sample_name}.freebayes.vcf"
    
    cmd = f"freebayes -f {reference} {input_bam} > {output_vcf}"
    run_command(cmd, "Call variants with FreeBayes")
    
    return output_vcf

def filter_variants(input_vcf, output_dir, sample_name):
    """Apply basic variant filters."""
    filtered_vcf = Path(output_dir) / f"{sample_name}.filtered.vcf"
    
    # Basic quality filtering
    cmd = f"""bcftools filter \\
        -i 'QUAL>20 && DP>10' \\
        {input_vcf} > {filtered_vcf}"""
    
    run_command(cmd, "Filter variants")
    
    return filtered_vcf

def main():
    parser = argparse.ArgumentParser(description="Variant Calling Pipeline")
    parser.add_argument("--bam", required=True, help="Input BAM file")
    parser.add_argument("--reference", required=True, help="Reference genome FASTA")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--sample", required=True, help="Sample name")
    parser.add_argument("--log", help="Log file path")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log)
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Mark duplicates
    marked_bam = mark_duplicates(args.bam, args.output, args.sample)
    
    # Call variants
    raw_vcf = call_variants_freebayes(marked_bam, args.reference, args.output, args.sample)
    
    # Filter variants
    filtered_vcf = filter_variants(raw_vcf, args.output, args.sample)
    
    logging.info(f"Variant calling completed successfully!")
    logging.info(f"Final VCF: {filtered_vcf}")

if __name__ == "__main__":
    main()