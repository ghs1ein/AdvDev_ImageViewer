import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping_pom'
datasets =[ 'PoM_footage']
frames = [
    '000198', '000234', '000347', '000398', '000412', '000456', '000478', '000501',
    '000501', '000523', '000523', '000524', '000534', '000556', '000567', '000578',
    '000589', '000629', '000698', '000723', '000745', '000745', '000763', '000767',
    '000789', '000789', '000834', '000856', '000867', '000878', '000890', '000891',
    '000901', '000912', '000912', '000934', '000945', '001090', '001098', '001145',
    '001167', '001178', '001189', '001209', '001212', '001247', '001289', '001334',
    '001356', '001378', '001387', '001423', '001467', '001478', '001523', '001534',
    '001623', '001623', '001634', '001645', '001667', '001673', '001678', '001734',
    '001745', '001756', '001756', '001767', '001789', '001856', '001856', '001878',
    '001890', '001890', '001901', '001912', '001923', '001934', '001945', '001945',
    '001956', '001967', '001982', '002067', '002109', '002145', '002145', '002156',
    '002189', '002212', '002234', '002234', '002345', '002398', '002401', '002423',
    '002445', '002456', '002456', '002456', '002467', '002478', '002501', '002567',
    '002590', '002598', '002612', '002623', '002634', '002634', '002698', '002719',
    '002734', '002756', '002778', '002790', '002793', '002801', '002801', '002812',
    '002823', '002823', '002845', '002867', '002876', '002923', '002934', '002945',
    '002945', '002967', '002981', '002987', '003032', '003109', '003109', '003109',
    '003123', '003145', '003165', '003165', '003167', '003219', '003234', '003267',
    '003289', '003298', '003298', '003298', '003312', '003312', '003334', '003421',
    '003421', '003421', '003421', '003434', '003456', '003490', '003498', '003501',
    '003512', '003523', '003545', '003546', '003567', '003654', '003654', '003678',
    '003690', '003701', '003721', '003723', '003776', '003789', '003823', '003834',
    '003845', '003867', '003867', '003889', '003901', '003945', '003982', '004012',
    '004037', '004053'
]


root_path_rgb = '/hd3/data/PoM_frames/full_edited/rgb'
root_path_fir = '/hd3/data/PoM_frames/full_edited/fir'
output_root_path = '/hd2/buf1ein/data/minima/pom'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_rgb_orig = 'symlinks/root_%s/pom/RGB' % experiment_name
symlink_fir_orig = 'symlinks/root_%s/pom/FIR' % experiment_name
symlink_output = 'symlinks/root_%s/pom/output' % experiment_name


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
json_dict['columns'] = ['RGB-orig', 'FIR-orig','homogr-warp', 'fund-mat-warp', 'dense-field-warp','warped-fir', 'certainty-map' ]
json_dict['root_path'] = [symlink_rgb_orig, symlink_fir_orig, symlink_output, symlink_output, symlink_output, symlink_output, symlink_output]

for ds in datasets:
    rgbs= []
    firs= []
    homogrs= []
    fund_mats = []
    dense_fields= []
    warped_firs = []
    certainty_maps = []
    for frame in frames:
        rgbs.append('frame_%s.jpg' % frame)
        firs.append('frame_%s.jpg' % frame)
        homogrs.append( 'fig1_frame_%s_fig2_frame_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( 'fig1_frame_%s_fig2_frame_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append( 'fig1_frame_%s_fig2_frame_%s_warped_intersection.jpg' % (frame, frame))
        warped_firs.append( 'fig1_frame_%s_fig2_frame_%s_warped_fir.jpg' % (frame, frame))
        certainty_maps.append( 'fig1_frame_%s_fig2_frame_%s_certainty.png' % (frame, frame))
    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields, warped_firs, certainty_maps))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping_pom.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)