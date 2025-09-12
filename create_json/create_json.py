import json
import os
from glob import glob
import warnings
import subprocess


# ROOT PATH where the data is stored
current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
camera = 'EVKOS04A10SE2'
# ROOT PATH where the data is stored
root_path = os.path.join('/hd2/data_hdr/evaluation/soft_imagepipe/jun_HDR_wboffset1.5gamma0.1_simi_wrt_polaris_ft0.0001_fixval_20250311')
#models = ['jun_HDR_noSG_noROI_20241014', 'jun_HDR_wboffset1.5gamma0.1_simi_wrt_polaris_ft0.0001_fixval_20250311']
dataset = f'RawCapture{camera}'
experiment_name = f'softpipe_evaluation_m0311_postBLC_avg_PR3_{camera}'


def create_symlink(src, dst):
    if not os.path.exists(os.path.join(current_file_dir, dst)):
        os.symlink(src, os.path.join(current_file_dir, dst))
    else:
        warnings.warn('Symbolic link already exists in %s. To overwrite, remove the old one first, else ignore.' % dst)
        # raise FileExistsError('Symbolic link already exists in %s' % dst)

symlink_dst_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'symlinks')
os.makedirs(symlink_dst_root, exist_ok=True)
symlink_rel_path = 'symlinks/root_%s' % experiment_name
symlink_dst = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path)
create_symlink(root_path, symlink_dst)

##### TO BE PREPARED BY USER #####

# Create list for first column of the table in order of rows
image_path_list_1 = glob(os.path.join(root_path, dataset, '*/*manual_avg.png'))
image_path_list_1 = [path.replace(root_path, '') for path in image_path_list_1]
image_path_list_2 = [path.replace('manual_avg', 'model_PostBLC_m1_sm0.5_avg_master') for path in image_path_list_1]

image_path_list_3 = [path.replace('manual_avg.png', 'manual_avg_PR3.png') for path in image_path_list_1]
image_path_list_4 = [path.replace('model_PostBLC_m1_sm0.5_avg_master', 'model_PostBLC_m1_sm0.5_avg_PR3') for path in image_path_list_2]
#image_path_list_5 = [path.replace('avg.png', 'PostBLC_m1_sm0.5_bitstol5_avg.png') for path in image_path_list_2]


# image_path_list_2 = glob(os.path.join(root_path, dataset, '*/board_output_likecamera*.png'))
# image_path_list_2 = [path.replace(root_path, '') for path in image_path_list_2]
# hist_path_list_2 = [path.replace('output', 'hist_output') for path in image_path_list_2]

drc_path_list_1 = [path.replace('manual_avg.png', 'Fr1_5_sm_drc.png') for path in image_path_list_1]
#hist_path_list_1 = [path.replace('model_avg.png', 'Fr1_5_avg_image_hist.png') for path in image_path_list_2]
#hist_path_list_2 = [path.replace('model.png', 'merged_hist.png') for path in image_path_list_1]

drc_path_list_2 = [path.replace('manual_avg_PR3.png', 'Fr1_5_sm_drc_PR3.png') for path in image_path_list_3]
#hist_path_list_2 = [path.replace('avg_image_hist.png', 'sm_bitstol_avg_image_hist.png') for path in hist_path_list_1]



#########################################
# # Filter image_path_list_1 to keep only items that have a corresponding file in image_path_list_2
# # We'll match by the basename (filename) for simplicity, but you can adjust as needed

# # Create a set of basenames from image_path_list_2 for fast lookup
# image_path_set_2 = set([os.path.basename(p) for p in image_path_list_2])

# # Filter image_path_list_1 and all dependent lists accordingly
# filtered_indices = [i for i, p in enumerate(image_path_list_1) if os.path.basename(p.replace('Fr1_model.png', 'model_avg.png')) in image_path_set_2]

# image_path_list_1 = [image_path_list_1[i] for i in filtered_indices]
# image_path_list_3 = [image_path_list_3[i] for i in filtered_indices]

##### TO BE PREPARED BY USER END #####

# Create the structure for the json. Do not change unless you know what you are doing

json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
# zip them in order of columns
display_list = zip(image_path_list_1, image_path_list_3, image_path_list_2, image_path_list_4, drc_path_list_1,  drc_path_list_2)
json_dict['root_path'] = [symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path]
json_dict['columns'] = ['manual_avg_master', 'manual_avg_PR3', 'model_postblc_m1_avg_master', 'model_postblc_m1_avg_PR3','dlc_blc_master', 'dlc_blc_PR3']

# Add data to the json and save it
for kk, item in enumerate(display_list):
    #dataset = item[0].split('/')[-3]
    if dataset not in json_dict['pairs']:
        json_dict['pairs'][dataset] = []
    json_dict['pairs'][dataset].append(item)

json_folder = os.path.join(current_file_dir, 'json')
os.makedirs(json_folder, exist_ok=True)
with open(os.path.join(json_folder, '%s.json' % experiment_name), 'w') as f:
    json.dump(json_dict, f, indent=4)


subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)