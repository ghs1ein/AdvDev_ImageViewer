import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping'
datasets =['FLIR_train', 'FLIR_mistakes']
frames = { 'FLIR_train' : ['00010','00046','00057','00207','00211','00224','01821','00286', '00355','00493', '00578',
          '00641','00674','00694','00769','00852','00857','00922','00930','00955','00960','00974','00985',
          '00993','00999','01010','01030','01083','01090','01094','01195','01495','01564','01568','01570', '01724',
          '01830', '02537', '02553', '02613', '02623', '02632', '02642', '02668', '02698', '02717', '02722',
          '02867', '02874', '02879', '02883', '02903', '02910', '02935', '02992', '02996', '03000', '03018', '03022'
          ],
          'FLIR_mistakes' : ['00211', '00286', '00578', '00852', '00999', '01030', '00922', '01090', '02642', '02668',
                             '02935', '02992', '03022']


}
flir_root_path_rgb = '/data/FLIR_ADAS_1_3/train/RGB'
flir_root_path_fir = '/data/FLIR_ADAS_1_3/train/thermal_8_bit'
flir_output_root_path = '/hd2/buf1ein/data/minima/flir'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_rgb_orig = 'symlinks/root_%s/FLIR/RGB' % experiment_name
symlink_fir_orig = 'symlinks/root_%s/FLIR/FIR' % experiment_name
symlink_output = 'symlinks/root_%s/FLIR/output' % experiment_name


def create_current_exp_symlink():
    # Create full directory structure for all symlinks
    for symlink in [symlink_rgb_orig, symlink_fir_orig, symlink_output]:
        symlink_full_path = os.path.join(current_file_dir, symlink)
        os.makedirs(os.path.dirname(symlink_full_path), exist_ok=True)
    
    # Create symlinks
    create_symlink(flir_root_path_rgb, symlink_rgb_orig)
    create_symlink(flir_root_path_fir, symlink_fir_orig)
    create_symlink(flir_output_root_path, symlink_output)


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
    frames1 = frames[ds]
    for frame in frames1:
        rgbs.append('FLIR_%s.jpg' % frame)
        firs.append('FLIR_%s.jpeg' % frame)
        homogrs.append( 'fig1_FLIR_%s_fig2_FLIR_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( 'fig1_FLIR_%s_fig2_FLIR_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append( 'fig1_FLIR_%s_fig2_FLIR_%s_warped_intersection.jpg' % (frame, frame))

    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)