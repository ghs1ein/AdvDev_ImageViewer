import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping_local_roof'
datasets =['roof_captures']
frames = ["21_00000", "21_00001", "21_00002", "21_00003", "21_00004", "21_00005", "21_00037", "21_00048", "21_00049", 
    "21_00050", "21_00051", "21_00052", "21_00053", "21_00054", "21_00055", "21_00057", "21_00058", "21_00059", 
    "21_00060", "21_00061", "21_00062", "21_00063", "21_00064", "21_00065", "22_00082", "23_00000", "23_00001", 
    "23_00002", "23_00003", "23_00004", "23_00005", "23_00006", "23_00007", "23_00008", "23_00011", "23_00015", 
    "23_00016", "23_00017", "23_00018", "23_00021", "23_00024", "23_00030", "23_00031", "23_00033", "23_00039", 
    "23_00047", "23_00054", "25_00050", "25_00053", "25_00055", "25_00057", "25_00059", "25_00060", "25_00062", 
    "25_00064", "26_00058", "26_00063", "27_00043", "28_00088", "28_00099", "32_00029", "36_00030", "36_00033", 
    "36_00043", "37_00002", "37_00007", "37_00009", "37_00012", "37_00014", "37_00016", "37_00017", "38_00092", 
    "38_00094", "38_00096", "39_00097"]

root_path_rgb = '/hd3/data/captures_051125/roof/rgb'
root_path_fir = '/hd3/data/captures_051125/roof/fir'
output_root_path = '/hd2/buf1ein/data/minima/local_roof'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_rgb_orig = 'symlinks/root_%s/local_roof/RGB' % experiment_name
symlink_fir_orig = 'symlinks/root_%s/local_roof/FIR' % experiment_name
symlink_output = 'symlinks/root_%s/local_roof/output' % experiment_name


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
json_dict['columns'] = ['RGB-orig', 'FIR-orig','homogr-warp', 'fund-mat-warp', 'dense-field-warp','fir-warped' ]
json_dict['root_path'] = [symlink_rgb_orig, symlink_fir_orig, symlink_output, symlink_output, symlink_output, symlink_output]

for ds in datasets:
    rgbs= []
    firs= []
    homogrs= []
    fund_mats = []
    dense_fields= []
    fir_warps = []
    for frame in frames:
        rgbs.append('rgb_%s.png' % frame)
        firs.append('fir_%s.png' % frame)
        homogrs.append( 'fig1_rgb_%s_fig2_fir_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( 'fig1_rgb_%s_fig2_fir_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append( 'fig1_rgb_%s_fig2_fir_%s_warped_intersection.jpg' % (frame, frame))
        fir_warps.append( 'fig1_rgb_%s_fig2_fir_%s_warped_fir.jpg' % (frame, frame))

    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields, fir_warps))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping_local_roof.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)