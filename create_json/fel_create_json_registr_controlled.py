import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


experiment_name = 'fir_rgb_warping_controlled'
datasets =[ 'angle', 'dist' ]
frames_angle = ['150cm0deg_0000', '150cm30deg_0001', '150cm60deg_0002', '150cm60deg_0003', '150cm85deg_0004', '150cm85deg_0005', '150cm85deg_0006',
                 '150cm0deg_0007', '150cm30deg_0008', '150cm30deg_0009', '150cm30deg_0010', '150cm60deg_0011', '150cm60deg_0012', '150cm60deg_0013', 
                 '150cm60deg_0014', '150cm85deg_0015', '150cm85deg_0016', '150cm85deg_0017', '200cm0deg_0018', '200cm0deg_0019', '200cm30deg_0020', 
                 '200cm30deg_0021', '200cm30deg_0022', '200cm30deg_0023', '200cm60deg_0024', '200cm60deg_0025', '200cm60deg_0026', '200cm60deg_0027', 
                 '200cm85deg_0028', '200cm85deg_0029', '200cm85deg_0030']
frames_dist = ["0_0002", "0_0003", "0_0004", "0_0005",

                "200cm_0006", "200cm_0007", "200cm_0008", "200cm_0009",

                "250cm_0010", "250cm_0011", "250cm_0012", "250cm_0013", "250cm_0014", "250cm_0015", "250cm_0016",

                "300cm_0019", "300cm_0020", "300cm_0021", "300cm_0022", "300cm_0023", "300cm_0024", "300cm_0025","300cm_0026", "300cm_0027", "300cm_0028", "300cm_0029", "300cm_0030", "300cm_0031", "300cm_0032",

                "350cm_0033", "350cm_0034", "350cm_0035", "350cm_0036", "350cm_0037",

                "400cm_0038", "400cm_0039", "400cm_0040", "400cm_0041", "400cm_0042", "400cm_0043","400cm_0044", "400cm_0045", "400cm_0046",

                "450cm_0047", "450cm_0048", "450cm_0049", "450cm_0050", "450cm_0051", "450cm_0052", "450cm_0053", "450cm_0054", "450cm_0055", "450cm_0056", "450cm_0057",

                "500cm_0058", "500cm_0059", "500cm_0060", "500cm_0061", "500cm_0062", "500cm_0063", "500cm_0064", "500cm_0065", "500cm_0066", "500cm_0067", "500cm_0068", "500cm_0069",

                "550cm_0070", "550cm_0071", "550cm_0072", "550cm_0073", "550cm_0074", "550cm_0075", "550cm_0076", "550cm_0077", "550cm_0078", "550cm_0079", "550cm_0080",

                "600cm_0081", "600cm_0082", "600cm_0083", "600cm_0084", "600cm_0085", "600cm_0086","600cm_0087", "600cm_0088", "600cm_0089", "600cm_0090", "600cm_0091", "600cm_0092", "600cm_0093",

                "650cm_0095", "650cm_0096", "650cm_0097", "650cm_0098", "650cm_0099", "650cm_0100", "650cm_0101", "650cm_0102", "650cm_0103", "650cm_0104", "650cm_0105", "650cm_0106", "650cm_0107",

                "700cm_0108", "700cm_0109", "700cm_0110", "700cm_0111", "700cm_0112", "700cm_0113","700cm_0114", "700cm_0115", "700cm_0116", "700cm_0117",

                "750cm_0118", "750cm_0119", "750cm_0120", "750cm_0121", "750cm_0122", "750cm_0123", "750cm_0124", "750cm_0125", "750cm_0126", "750cm_0127", "750cm_0128", "750cm_0129",

                "800cm_0130", "800cm_0131", "800cm_0132", "800cm_0133", "800cm_0134", "800cm_0135","800cm_0136", "800cm_0137", "800cm_0138", "800cm_0139", "800cm_0140", "800cm_0141",
                "800cm_0142", "800cm_0143",

                "850cm_0144", "850cm_0145", "850cm_0146", "850cm_0147", "850cm_0148", "850cm_0149", "850cm_0150", "850cm_0151", "850cm_0152", "850cm_0153", "850cm_0154",

                "900cm_0155", "900cm_0156", "900cm_0157", "900cm_0158", "900cm_0159", "900cm_0160","900cm_0161", "900cm_0162", "900cm_0163", "900cm_0164", "900cm_0165", "900cm_0166",
                "900cm_0167", "900cm_0168", "900cm_0169",

                "950cm_0170", "950cm_0171", "950cm_0172", "950cm_0173", "950cm_0174", "950cm_0175","950cm_0176", "950cm_0177", "950cm_0178", "950cm_0179", "950cm_0180", "950cm_0181",
                "950cm_0182", "950cm_0183",

                "1000cm_0185", "1000cm_0186", "1000cm_0187", "1000cm_0188", "1000cm_0189","1000cm_0190", "1000cm_0191", "1000cm_0192", "1000cm_0193", "1000cm_0194", "1000cm_0195",

                "1050cm_0196", "1050cm_0197", "1050cm_0198", "1050cm_0199", "1050cm_0200","1050cm_0201", "1050cm_0202", "1050cm_0203", "1050cm_0204", "1050cm_0205",
                "1050cm_0206", "1050cm_0207", "1050cm_0208", "1050cm_0209", "1050cm_0210",

                "1100cm_0211", "1100cm_0212", "1100cm_0213", "1100cm_0214", "1100cm_0215", "1100cm_0216", "1100cm_0217", "1100cm_0218", "1100cm_0219", "1100cm_0220",
                "1100cm_0221", "1100cm_0222", "1100cm_0223", "1100cm_0224", "1100cm_0225",

                "1150cm_0226", "1150cm_0227", "1150cm_0228", "1150cm_0229", "1150cm_0230","1150cm_0231", "1150cm_0232", "1150cm_0233", "1150cm_0234", "1150cm_0235",
                "1150cm_0236", "1150cm_0237", "1150cm_0238", "1150cm_0239", "1150cm_0240", ]


root_path = '/hd3/data/'
output_root_path = '/hd2/buf1ein/data/minima/'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

symlink_orig = 'symlinks/root_%s/controlled/orig' % experiment_name
symlink_output = 'symlinks/root_%s/controlled/output' % experiment_name


def create_current_exp_symlink():
    # Create full directory structure for all symlinks
    for symlink in [symlink_orig, symlink_output]:
        symlink_full_path = os.path.join(current_file_dir, symlink)
        os.makedirs(os.path.dirname(symlink_full_path), exist_ok=True)
    
    # Create symlinks
    create_symlink(root_path, symlink_orig)
    create_symlink(output_root_path, symlink_output)


create_current_exp_symlink()
##### TO BE PREPARED BY USER #####
json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
json_dict['columns'] = ['RGB-orig', 'FIR-orig','homogr-warp', 'fund-mat-warp', 'dense-field-warp','warped-fir', 'certainty-map' ]
json_dict['root_path'] = [symlink_orig, symlink_orig, symlink_output, symlink_output, symlink_output, symlink_output, symlink_output]

for ds in datasets:
    if ds == 'angle':
        frames = frames_angle
        rgb = 'captures_051225_angle/rgb'
        fir = 'captures_051225_angle/fir'
        out = 'local_angle'
    elif ds == 'dist':
        frames = frames_dist
        rgb = 'captures_051225_dist/rgb'
        fir = 'captures_051225_dist/fir'
        out = 'local_dist'
    rgbs= []
    firs= []
    homogrs= []
    fund_mats = []
    dense_fields= []
    warped_firs = []
    certainty_maps = []
    for frame in frames:
        rgbs.append(rgb + '/rgb_%s.png' % frame)
        firs.append(fir + '/fir_%s.png' % frame)
        homogrs.append( out + '/fig1_rgb_%s_fig2_fir_%s_fused_homography_roma.jpg' % (frame, frame))
        fund_mats.append( out + '/fig1_rgb_%s_fig2_fir_%s_fused_fundamental_roma.jpg' % (frame, frame))
        dense_fields.append(out + '/fig1_rgb_%s_fig2_fir_%s_warped_intersection.jpg' % (frame, frame))
        warped_firs.append( out + '/fig1_rgb_%s_fig2_fir_%s_warped_fir.jpg' % (frame, frame))
        certainty_maps.append( out + '/fig1_rgb_%s_fig2_fir_%s_certainty.png' % (frame, frame))
    rows = list(zip(rgbs, firs, homogrs, fund_mats, dense_fields, warped_firs, certainty_maps))

    json_dict['pairs'][ds] = rows

output_fname = 'json/fel_rgb_fir_warping_controlled.json'
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)