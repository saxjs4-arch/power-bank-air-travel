"""Rebuild the study and the publication figures in this checkout. No downloads or account required."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--no-figures', action='store_true',
                     help='Rebuild the numbers and all tables with NumPy only')
    args = cli.parse_args()
    if not __debug__:
        raise SystemExit('Run without -O to enable the numerical checks.')
    stages = ['run', 'calculate', 'recent_buyers', 'marginal_savings_check',
              'check_paths', 'materials', 'power_check', 'solar', 'tables', 'verify']
    stages += ['model_to_plots', 'transition']
    if not args.no_figures:
        stages += ['render_figures']
    for stage in stages:
        print(f'\nRunning {stage}.py', flush=True)
        subprocess.run([sys.executable, str(ROOT/(stage+'.py'))], cwd=ROOT, check=True)
    if not args.no_figures:
        for label in ('1','2','3','4','S1','S2','S3','S4'):
            for suffix in ('pdf','svg','png','tiff'):
                file = ROOT/'Figures'/f'Figure_{label}.{suffix}'
                if not file.is_file() or file.stat().st_size == 0:
                    raise RuntimeError(f'Missing figure output {file.name}')
        print('Generated eight figures in PDF, SVG, PNG and TIFF formats.')
    print('Replication finished.')


if __name__ == '__main__':
    main()
