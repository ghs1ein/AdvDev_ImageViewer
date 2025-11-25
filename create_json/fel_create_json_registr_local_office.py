import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping_local_office'
datasets =['office_captures', 'static_office_captures']
video_frames = ['14_00016','14_00017', '14_00018', '14_00019', '14_00020', '14_00021', '14_00022', '14_00023', '14_00026', '15_00035', '15_00038', '15_00039', '15_00043','15_00044', '15_00045','15_00046','15_00047','15_00048', '16_00016', '16_00018', '16_00020', 
          '16_00021', '16_00022', '16_00023','16_00024','16_00025', '16_00026','16_00027','16_00036', '16_00037', '16_00038', '16_00039','16_00040','16_00041','16_00043', '16_00057', '16_00060','16_00061','16_00062','16_00063', '16_00064','16_00065','16_00066',
          '16_00067', '16_00068','16_00069','16_00070','16_00071','16_00072', '16_00073','16_00074','16_00075', '16_00076', '16_00078', '16_00080', '16_00081', '16_00082', '16_00083', '16_00085', '16_00087', 
          '16_00089', '16_00096', '16_00098', '17_00005', '17_00008', '17_00010', '17_00011', '17_00012', '17_00013', '17_00029','17_00030', '17_00031', '17_00032','17_00033','17_00043','17_00044','17_00045', 
          '17_00046','17_00047','17_00048','17_00064','17_00065','17_00066','17_00067','17_00068','17_00069','17_00070', '17_00071', '17_00072', '17_00073', '17_00074', '17_00075', '17_00076', '17_00081','18_00030', '18_00032',
          '18_00035','18_00041','18_00043','18_00045','18_00049','18_00053','18_00054','18_00057','18_00062','18_00065', '19_00051', '19_00062', '19_00063',
          '19_00066','19_00070','19_00071','19_00072','19_00073','19_00074','19_00075', '19_00076','19_00079','19_00090','19_00091','19_00092','19_00093', '19_00094','19_00095','19_00096','19_00099', '20_00027', '20_00029', 
          '20_00031', '20_00032', '20_00033', '20_00034', '20_00035', '20_00047', '20_00050', '20_00069', '20_00072', '20_00074', '20_00079', '20_00081', '20_00084']
static_frames = ['0_0023', '0_0024', '0_0025', '0_0026', '0_0027', '0_0028', '0_0029', '0_0030',
                 '0_0033', '0_0034', '0_0036', '0_0037', '0_0038', '0_0039', '0_0040',
                 '0_0041', '0_0042', '0_0043', '0_0044', '0_0045', '0_0046', '0_0047', '0_0048',
                 '0_0049', '0_0051', '0_0052', '0_0053', '0_0054', '0_0055', '0_0056',
                 '0_0057', '0_0058', '0_0059', '0_0060']


root_path_rgb = '/hd3/data/captures_051125/office/rgb'
root_path_fir = '/hd3/data/captures_051125/office/fir'
output_root_path = '/hd2/buf1ein/data/minima/local_office'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_rgb_orig = 'symlinks/root_%s/local_office/RGB' % experiment_name
symlink_fir_orig = 'symlinks/root_%s/local_office/FIR' % experiment_name
symlink_output = 'symlinks/root_%s/local_office/output' % experiment_name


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
    if ds == 'office_captures':
        frames = video_frames
    else :
        frames = static_frames
    rgbs= []
    firs= []
    homogrs= []
    fund_mats = []
    dense_fields= []
    warped_firs = []
    certainty_maps = []
    for frame in frames:
        rgbs.append('rgb_%s.png' % frame)
        firs.append('fir_%s.png' % frame)
        homogrs.append( 'fig1_rgb_%s_fig2_fir_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( 'fig1_rgb_%s_fig2_fir_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append( 'fig1_rgb_%s_fig2_fir_%s_warped_intersection.jpg' % (frame, frame))
        warped_firs.append( 'fig1_rgb_%s_fig2_fir_%s_warped_fir.jpg' % (frame, frame))
        certainty_maps.append( 'fig1_rgb_%s_fig2_fir_%s_certainty.png' % (frame, frame))

    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields, warped_firs, certainty_maps))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping_local_office.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)