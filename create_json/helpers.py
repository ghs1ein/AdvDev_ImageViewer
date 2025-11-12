import os
from pathlib import Path
import warnings


def filter_file_list(file_list, filters, keep):
    """
    Filters file_list based on strings in filter_file.
    If keep is True, only keep files whose names contain any of the filter strings.
    If keep is False, remove files whose names contain any of the filter strings.
    """
    if type(filters) in [list, tuple]:
        filter_strings = filters
    elif type(filters) == str:
        # Read filter strings from file, stripping whitespace and skipping empty lines
        with open(filters, 'r') as f:
            filter_strings = [line.strip() for line in f if line.strip()]
    else:
        raise TypeError('filters must be list, tuple or str')
    
    matches_any = lambda filename: any(s in str(filename) for s in filter_strings)
    
    if keep:
        return [f for f in file_list if matches_any(f)]
    else:
        return [f for f in file_list if not matches_any(f)]
    
def create_symlink(src, dst):
    current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    if not os.path.exists(os.path.join(current_file_dir, dst)):
        os.symlink(src, os.path.join(current_file_dir, dst))
    else:
        warnings.warn('Symbolic link already exists in %s. To overwrite, remove the old one first, else ignore.' % dst)
        # raise FileExistsError('Symbolic link already exists in %s' % dst)
