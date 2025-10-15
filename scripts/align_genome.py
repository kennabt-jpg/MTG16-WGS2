#!/usr/bin/env python3
"""
Whole Genome Alignment Pipeline
A comprehensive script for aligning whole genome sequencing data using BWA-MEM.
"""

import os
import sys
import argparse
import subprocess
import logging
from pathlib import Path
import time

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
    
    start_time = time.time()
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    end_time = time.time()
    
    if result.returncode != 0:
        logging.error(f"Command failed: {cmd}")
        logging.error(f"Error: {result.stderr}")
        sys.exit(1)
    
    logging.info(f"Completed in {end_time - start_time:.2f} seconds")
    return result

def check_dependencies():
    """Check if required tools are available."""
    tools = ['bwa', 'samtools', 'fastqc']
    missing_tools = []
    
    for tool in tools:
        result = subprocess.run(f"which {tool}", shell=True, capture_output=True)
        if result.returncode != 0:
            missing_tools.append(tool)
    
    if missing_tools:
        logging.error(f"Missing tools: {', '.join(missing_tools)}")
        logging.error("Please install missing tools using conda: conda install -c bioconda <tool>")
        sys.exit(1)

def quality_control(fastq1, fastq2, output_dir):
    """Run FastQC on input files."""
    logging.info("Running quality control with FastQC...")
    
    qc_dir = Path(output_dir) / "quality_control"
    qc_dir.mkdir(exist_ok=True)
    
    cmd = f"fastqc -o {qc_dir} {fastq1} {fastq2}"
    run_command(cmd, "FastQC quality control")

def index_reference(reference_fasta):
    """Index reference genome with BWA."""
    logging.info("Indexing reference genome...")
    
    # Check if index already exists
    index_files = [f"{reference_fasta}.{ext}" for ext in ['amb', 'ann', 'bwt', 'pac', 'sa']]
    if all(os.path.exists(f) for f in index_files):
        logging.info("Reference index already exists, skipping...")
        return
    
    cmd = f"bwa index {reference_fasta}"
    run_command(cmd, "BWA index reference genome")

def align_reads(fastq1, fastq2, reference, output_dir, sample_name, threads=8):
    """Align paired-end reads using BWA-MEM."""
    logging.info(f"Aligning reads for sample: {sample_name}")
    
    # Define output files
    sam_file = Path(output_dir) / f"{sample_name}.sam"
    bam_file = Path(output_dir) / f"{sample_name}.bam"
    sorted_bam = Path(output_dir) / f"{sample_name}.sorted.bam"
    
    # BWA alignment
    rg_header = f"@RG\\tID:{sample_name}\\tSM:{sample_name}\\tPL:ILLUMINA"
    cmd = f"bwa mem -t {threads} -R '{rg_header}' {reference} {fastq1} {fastq2} > {sam_file}"
    run_command(cmd, "BWA-MEM alignment")
    
    # Convert SAM to BAM
    cmd = f"samtools view -Sb {sam_file} > {bam_file}"
    run_command(cmd, "Convert SAM to BAM")
    
    # Sort BAM file
    cmd = f"samtools sort -@ {threads} -o {sorted_bam} {bam_file}"
    run_command(cmd, "Sort BAM file")
    
    # Index sorted BAM
    cmd = f"samtools index {sorted_bam}"
    run_command(cmd, "Index sorted BAM file")
    
    # Generate alignment statistics
    stats_file = Path(output_dir) / f"{sample_name}.stats.txt"
    cmd = f"samtools stats {sorted_bam} > {stats_file}"
    run_command(cmd, "Generate alignment statistics")
    
    # Clean up intermediate files
    os.remove(sam_file)
    os.remove(bam_file)
    
    logging.info(f"Alignment complete. Output: {sorted_bam}")
    return sorted_bam

def main():
    parser = argparse.ArgumentParser(description="Whole Genome Alignment Pipeline")
    parser.add_argument("--fastq1", required=True, help="Path to forward reads (R1)")
    parser.add_argument("--fastq2", required=True, help="Path to reverse reads (R2)")
    parser.add_argument("--reference", required=True, help="Path to reference genome FASTA")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--sample", required=True, help="Sample name")
    parser.add_argument("--threads", type=int, default=8, help="Number of threads (default: 8)")
    parser.add_argument("--skip-qc", action="store_true", help="Skip quality control step")
    parser.add_argument("--log", help="Log file path")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log)
    
    # Check dependencies
    check_dependencies()
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Run quality control
    if not args.skip_qc:
        quality_control(args.fastq1, args.fastq2, args.output)
    
    # Index reference genome
    index_reference(args.reference)
    
    # Align reads
    aligned_bam = align_reads(
        args.fastq1, args.fastq2, args.reference, 
        args.output, args.sample, args.threads
    )
    
    logging.info(f"Pipeline completed successfully!")
    logging.info(f"Final output: {aligned_bam}")

if __name__ == "__main__":
    main()