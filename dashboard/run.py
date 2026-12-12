# Launch with an explicit light theme, independent of working directory.
from pathlib import Path
import os, sys
from streamlit.web import cli
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.argv=['streamlit','run',str(root/'dashboard/app.py'),'--theme.base=light','--theme.primaryColor=#0071E3','--theme.backgroundColor=#F5F5F7','--theme.secondaryBackgroundColor=#FFFFFF','--theme.textColor=#1D1D1F']
cli.main()
