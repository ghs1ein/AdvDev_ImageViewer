import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping_stijn_night'
datasets =[ '080124_2', '080124_3', '191223_6' ]
frames_080124_2 = [
    '000021', '000023', '000034', '000045', '000076', '000087', '000098', '000112', '000134', '000145', '000156', '000167',
    '000178', '000189', '000203', '000215', '000227', '000234', '000241', '000256', '000268', '000276', '000289', '000294',
    '000305', '000312', '000318', '000328', '000342', '000349', '000356', '000367', '000379', '000387', '000392', '000401',
    '000416', '000423', '000429', '000445', '000454', '000461', '000467', '000478', '000489', '000495', '000502', '000508',
    '000524', '000531', '000537', '000546', '000558', '000567', '000572', '000577', '000584', '000589', '000601', '000607',
    '000612', '000619', '000629', '000635', '000643', '000651', '000663', '000668', '000687', '000694',
]
frames_080124_3 = [
    '000019', '000042', '000067', '000083', '000098', '000105', '000137', '000145', '000161', '000176', '000183', '000203',
    '000223', '000239', '000254', '000261', '000289', '000301', '000317', '000332', '000339', '000356', '000389', '000395',
    '000410', '000417', '000421', '000445', '000467', '000473', '000488', '000495', '000498', '000545', '000551', '000556',
    '000567', '000573', '000612', '000629', '000634', '000651', '000690', '000701', '000707', '000712', '000729', '000756',
    '000785', '000790', '000807', '000823', '000834', '000863', '000868', '000885', '000889', '000901', '000912', '000941',
    '000946', '000963', '000978', '001019', '001024', '001034', '001041', '001078',
]
frames_191223_6 = [
    '000005', '000014', '000019', '000023', '000031', '000036', '000042', '000047', '000053', '000058', '000064', '000067',
    '000075', '000078', '000083', '000089', '000091', '000094', '000098', '000102', '000111', '000117', '000125', '000129',
    '000134', '000138', '000144', '000147', '000151', '000157', '000162', '000165', '000168', '000171', '000176', '000179',
    '000187', '000189', '000196', '000201', '000203', '000209', '000215', '000223', '000224', '000231', '000234', '000237',
    '000242', '000245', '000248', '000256', '000261', '000268', '000274', '000276', '000281', '000283', '000286', '000289',
    '000291', '000295', '000297', '000302', '000304', '000306', '000308', '000312', '000318', '000319',
]


root_path_rgb = '/hd3/data/stijn_night_synced/'
root_path_fir = '/hd3/data/stijn_night_synced/'
output_root_path = '/hd2/buf1ein/data/minima/stijn_night/'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_rgb_orig = 'symlinks/root_%s/stijn_night/RGB' % experiment_name
symlink_fir_orig = 'symlinks/root_%s/stijn_night/FIR' % experiment_name
symlink_output = 'symlinks/root_%s/stijn_night/output' % experiment_name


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
    if ds == '080124_2':
        frames = frames_080124_2
    elif ds == '080124_3':
        frames = frames_080124_3
    elif ds == '191223_6':
        frames = frames_191223_6
    rgbs= []
    firs= []
    homogrs= []
    fund_mats = []
    dense_fields= []
    warped_firs = []
    certainty_maps = []
    for frame in frames:
        rgbs.append(ds + '/rgb/frame_%s.jpg' % frame)
        firs.append(ds + '/fir/frame_%s.jpg' % frame)
        homogrs.append( ds + '/fig1_frame_%s_fig2_frame_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( ds + '/fig1_frame_%s_fig2_frame_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append(ds + '/fig1_frame_%s_fig2_frame_%s_warped_intersection.jpg' % (frame, frame))
        warped_firs.append( ds + '/fig1_frame_%s_fig2_frame_%s_warped_fir.jpg' % (frame, frame))
        certainty_maps.append( ds + '/fig1_frame_%s_fig2_frame_%s_certainty.png' % (frame, frame))
    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields, warped_firs, certainty_maps))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping_stijn.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)