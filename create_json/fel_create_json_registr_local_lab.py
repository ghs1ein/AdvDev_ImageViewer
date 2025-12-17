import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping_local_lab'
datasets =['lab_captures']
frames = ['2_00027', '3_00017', '3_00055', '3_00062', '3_00068', '3_00070', '3_00090', '4_00022', '5_00094', '6_00016', '6_00051', '6_00057', '6_00064', '7_00039', '8_00072', '9_00003', '9_00037', '9_00051', '10_00037',
       '10_00069', '12_00007', '13_00025', '13_00062', '13_00065', '13_00083', '13_00090']

root_path_rgb = '/hd3/data/captures_051125/lab/rgb'
root_path_fir = '/hd3/data/captures_051125/lab/fir'
output_root_path = '/hd2/buf1ein/data/minima/local_lab'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_rgb_orig = 'symlinks/root_%s/local_lab/RGB' % experiment_name
symlink_fir_orig = 'symlinks/root_%s/local_lab/FIR' % experiment_name
symlink_output = 'symlinks/root_%s/local_lab/output' % experiment_name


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
json_dict['columns'] = ['RGB-orig', 'FIR-orig','homogr-warp', 'fund-mat-warp', 'dense-field-warp', 'fir-warped', 'certainty-map']
json_dict['root_path'] = [symlink_rgb_orig, symlink_fir_orig, symlink_output, symlink_output, symlink_output, symlink_output, symlink_output]

for ds in datasets:
    rgbs= []
    firs= []
    homogrs= []
    fund_mats = []
    dense_fields= []
    fir_warps = []
    c_maps = []
    for frame in frames:
        rgbs.append('rgb_%s.png' % frame)
        firs.append('fir_%s.png' % frame)
        homogrs.append( 'fig1_rgb_%s_fig2_fir_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( 'fig1_rgb_%s_fig2_fir_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append( 'fig1_rgb_%s_fig2_fir_%s_warped_intersection.jpg' % (frame, frame))
        fir_warps.append( 'fig1_rgb_%s_fig2_fir_%s_warped_fir.jpg' % (frame, frame))
        c_maps.append( 'fig1_rgb_%s_fig2_fir_%s_certainty.png' % (frame, frame))

    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields, fir_warps, c_maps))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping_local_lab.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)