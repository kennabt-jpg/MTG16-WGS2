<!-- Bioinformatics Whole Genome Sequence Alignment Workspace -->

This workspace is configured for whole genome sequence alignment and analysis. It includes:

## Project Structure
- `data/`: Raw sequencing data (FASTQ files)
- `reference/`: Reference genomes and indices
- `aligned/`: Aligned sequence data (SAM/BAM files)
- `results/`: Analysis results and outputs
- `scripts/`: Python scripts and utilities
- `notebooks/`: Jupyter notebooks for interactive analysis
- `environments/`: Conda environment configurations

## Key Tools and Libraries
- **Aligners**: BWA, Bowtie2, minimap2, STAR
- **Processing**: samtools, bcftools, GATK
- **Python**: BioPython, pysam, pandas, numpy, matplotlib
- **Analysis**: Jupyter notebooks for interactive workflows

## Workflow Guidelines
1. Store raw FASTQ files in `data/raw/`
2. Download/prepare reference genomes in `reference/`
3. Run alignment scripts from `scripts/`
4. Store aligned data in `aligned/`
5. Perform analysis in Jupyter notebooks
6. Save results in `results/`

## Environment Setup
Use conda environment for reproducible analysis:
```bash
conda env create -f environments/genomics.yml
conda activate genomics
```