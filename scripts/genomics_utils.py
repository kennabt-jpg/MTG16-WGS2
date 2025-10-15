#!/usr/bin/env python3
"""
Genomics Utilities
Helper functions for common bioinformatics tasks
"""

import os
import subprocess
import pandas as pd
from pathlib import Path
import logging

def setup_workspace_logging(log_file="genomics_analysis.log"):
    """Set up logging for genomics analysis."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def check_file_exists(file_path, description="File"):
    """Check if a file exists and log result."""
    logger = logging.getLogger(__name__)
    if os.path.exists(file_path):
        logger.info(f"✓ {description} found: {file_path}")
        return True
    else:
        logger.warning(f"✗ {description} not found: {file_path}")
        return False

def run_command_safe(command, log_output=True):
    """Run a command safely with logging."""
    logger = logging.getLogger(__name__)
    
    logger.info(f"Running command: {command}")
    
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True, 
            check=True
        )
        
        if log_output and result.stdout:
            logger.info(f"Output: {result.stdout.strip()}")
            
        return result
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {command}")
        logger.error(f"Error: {e.stderr}")
        raise

def get_sample_info(data_dir):
    """Extract sample information from data directory."""
    data_path = Path(data_dir)
    samples = {}
    
    # Look for FASTQ files
    fastq_files = list(data_path.glob("*.fastq*"))
    
    for fastq_file in fastq_files:
        # Extract sample name (assumes format: sample_R1.fastq.gz)
        filename = fastq_file.name
        if "_R1" in filename:
            sample_name = filename.split("_R1")[0]
            if sample_name not in samples:
                samples[sample_name] = {}
            samples[sample_name]["R1"] = str(fastq_file)
        elif "_R2" in filename:
            sample_name = filename.split("_R2")[0]
            if sample_name not in samples:
                samples[sample_name] = {}
            samples[sample_name]["R2"] = str(fastq_file)
    
    return samples

def create_sample_sheet(data_dir, output_file="sample_sheet.csv"):
    """Create a sample sheet from data directory."""
    samples = get_sample_info(data_dir)
    
    sample_data = []
    for sample_name, files in samples.items():
        sample_data.append({
            "Sample_ID": sample_name,
            "R1_File": files.get("R1", ""),
            "R2_File": files.get("R2", ""),
            "Sample_Type": "WGS",  # Default
            "Species": "Unknown",  # To be filled
            "Description": ""  # To be filled
        })
    
    df = pd.DataFrame(sample_data)
    df.to_csv(output_file, index=False)
    
    logger = logging.getLogger(__name__)
    logger.info(f"Sample sheet created: {output_file}")
    
    return df

def validate_environment():
    """Validate that required tools are available."""
    required_tools = [
        "bwa", "samtools", "bcftools", "fastqc", 
        "cutadapt", "python", "jupyter"
    ]
    
    logger = logging.getLogger(__name__)
    missing_tools = []
    
    for tool in required_tools:
        try:
            result = subprocess.run(
                f"which {tool}", 
                shell=True, 
                capture_output=True, 
                text=True
            )
            if result.returncode == 0:
                logger.info(f"✓ {tool} found")
            else:
                missing_tools.append(tool)
                logger.warning(f"✗ {tool} not found")
        except:
            missing_tools.append(tool)
            logger.warning(f"✗ {tool} not found")
    
    if missing_tools:
        logger.error(f"Missing tools: {', '.join(missing_tools)}")
        logger.error("Run: conda activate genomics")
        logger.error("Or install missing tools with: conda install -c bioconda <tool_name>")
        return False
    else:
        logger.info("All required tools are available!")
        return True

def estimate_runtime(fastq_file, reference_size_gb=3.0):
    """Estimate runtime for alignment based on file sizes."""
    if not os.path.exists(fastq_file):
        return "Unknown - file not found"
    
    file_size_gb = os.path.getsize(fastq_file) / (1024**3)
    
    # Rough estimates (very approximate)
    # BWA-MEM: ~30-60 minutes per GB of FASTQ for human genome
    estimated_minutes = file_size_gb * 45 * (reference_size_gb / 3.0)
    
    hours = int(estimated_minutes // 60)
    minutes = int(estimated_minutes % 60)
    
    return f"~{hours}h {minutes}m (very rough estimate)"

def get_system_info():
    """Get basic system information for resource planning."""
    try:
        # Get CPU count
        cpu_count = os.cpu_count()
        
        # Get memory info (Linux/Mac)
        try:
            if os.name == 'posix':
                # Try to get memory info
                result = subprocess.run(
                    "free -h | grep '^Mem' || sysctl hw.memsize", 
                    shell=True, 
                    capture_output=True, 
                    text=True
                )
                memory_info = result.stdout.strip()
            else:
                memory_info = "Memory info not available"
        except:
            memory_info = "Memory info not available"
        
        return {
            "CPU_cores": cpu_count,
            "Memory_info": memory_info,
            "Recommended_threads": min(cpu_count - 1, 8) if cpu_count > 1 else 1
        }
        
    except Exception as e:
        return {"Error": str(e)}

if __name__ == "__main__":
    # Example usage
    logger = setup_workspace_logging()
    
    print("Genomics Workspace Utilities")
    print("=" * 40)
    
    # Validate environment
    print("\n1. Validating environment...")
    validate_environment()
    
    # Get system info
    print("\n2. System information:")
    sys_info = get_system_info()
    for key, value in sys_info.items():
        print(f"   {key}: {value}")
    
    # Create sample sheet if data directory exists
    data_dir = "../data/raw"
    if os.path.exists(data_dir):
        print(f"\n3. Creating sample sheet from {data_dir}...")
        create_sample_sheet(data_dir)
    else:
        print(f"\n3. Data directory {data_dir} not found - skipping sample sheet creation")
    
    print("\nUtilities check complete!")