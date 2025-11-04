import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping_local'
datasets =['captures']
frames = ['00013','00015','00035','00045','00052','00067', '00076','00080','00085','00090','00095']

root_path_rgb = '/hd3/data/captures/rgb'
root_path_fir = '/hd3/data/captures/fir'
output_root_path = '/hd2/buf1ein/data/minima/local'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_rgb_orig = 'symlinks/root_%s/local/RGB' % experiment_name
symlink_fir_orig = 'symlinks/root_%s/local/FIR' % experiment_name
symlink_output = 'symlinks/root_%s/local/output' % experiment_name


def create_current_exp_symlink():
    # Create full directory structure for all symlinks
    for symlink in [symlink_rgb_orig, symlink_fir_orig, symlink_output]:
        symlink_full_path = os.path.join(current_file_dir, symlink)
        os.makedirs(os.path.dirname(symlink_full_path), exist_ok=True)
    
    # Create symlinks
    create_symlink(root_path_rgb, symlink_rgb_orig)
    create_symlink(root_path_fir, symlink_fir_orig)
    create_symlink(output_root_path, symlink_output)


create_current_exp_symlink()
##### TO BE PREPARED BY USER #####
json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
json_dict['columns'] = ['RGB-orig', 'FIR-orig','homogr-warp', 'fund-mat-warp', 'dense-field-warp']
json_dict['root_path'] = [symlink_rgb_orig, symlink_fir_orig, symlink_output, symlink_output, symlink_output]

for ds in datasets:
    rgbs= []
    firs= []
    homogrs= []
    fund_mats = []
    dense_fields= []
    for frame in frames:
        rgbs.append('rgb_%s.png' % frame)
        firs.append('fir_%s.png' % frame)
        homogrs.append( 'fig1_rgb_%s_fig2_fir_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( 'fig1_rgb_%s_fig2_fir_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append( 'fig1_rgb_%s_fig2_fir_%s_warped_intersection.jpg' % (frame, frame))

    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping_local.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)