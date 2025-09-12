import json
import os
from glob import glob
import warnings
import subprocess


current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

experiment_name = f'jun_softpipe_retuned_model_vs_old_model_w_blc'
# ROOT PATH where the data is stored
root_path = os.path.join('/hd2/data_hdr/evaluation/soft_imagepipe')
folders = ['jun_HDR_noSG_noROI_20241014', 'jun_HDR_retune_gui_20250804']
model = ''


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
#image_name_list = [os.path.basename(folder) for folder in glob(os.path.join(root_path, '*/'))]

image_path_list_1 = glob(os.path.join(root_path, folders[0], '*/*/*manual_avg.jpg'))
image_path_list_1 = [path.replace(root_path, '') for path in image_path_list_1]
image_path_list_2 = [path.replace('manual', 'model') for path in image_path_list_1]
image_path_list_3 = [path.replace('manual', 'model_PostBLC_m4_sm2.5') for path in image_path_list_1]
drc_path_list_1 = [path.replace('manual_avg.jpg', 'drc.png') for path in image_path_list_1]
#hist_path_list_1 = [path.replace('5_drc', '5_avg_image_hist') for path in drc_path_list_1]

#image_path_list_2 = glob(os.path.join(root_path, folders[1], model, dataset, '*/*/board_output_CustomCE.png'))
image_path_list_4 = [path.replace(folders[0], folders[1]) for path in image_path_list_2]
image_path_list_5 = [path.replace(folders[0], folders[1]) for path in image_path_list_3]
drc_path_list_2 = [path.replace(folders[0], folders[1]) for path in drc_path_list_1]
#hist_path_list_2 = [path.replace('5_drc', '5_avg_image_hist') for path in drc_path_list_2]

#image_path_list_5 = [path.replace('model_avg.png', 'manual_avg.png') for path in image_path_list_1]

# image_path_list_3 = glob(os.path.join(root_path, folders[0], model, dataset, '*/*/board_output_likecamera*.png'))
# image_path_list_3 = [path.replace(root_path, '') for path in image_path_list_3]
# hist_path_list_3 = [path.replace('output', 'hist_output') for path in image_path_list_3]
# #image_name_list_2 = [os.path.join(*path.split('/')[-3:])[:-7] for path in image_path_list_2]

# drc_path_list_3 = glob(os.path.join(root_path, folders[0], model, dataset, '*/*/drc_*.png'))
# drc_path_list_3 = [path.replace(root_path, '') for path in drc_path_list_3]
# boost_path_list_3 = [path.replace('drc', 'boost_table') for path in drc_path_list_3]
# #image_name_list_3 = [os.path.join(*path.split('/')[-3:])[:-7] for p    ath in image_path_list_3]

# drc_path_list_4 = glob(os.path.join(root_path, folders[1], model, dataset, '*/*/drc_*.png'))
# drc_path_list_4 = [path.replace(root_path, '') for path in drc_path_list_4]
# boost_path_list_4 = [path.replace('drc', 'boost_table') for path in drc_path_list_4]

##### TO BE PREPARED BY USER END #####

# Create the structure for the json. Do not change unless you know what you are doing

json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
# zip them in order of columns
display_list = zip(image_path_list_1, image_path_list_2, image_path_list_4, image_path_list_3, image_path_list_5, drc_path_list_1, drc_path_list_2)
json_dict['root_path'] = [symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path]
json_dict['columns'] = ['manual', 'hdrmodel_first', 'hdrmodel_retune', 'hdrmodel_first_postBLC_m4', 'hdrmodel_return_postBLC_m4', 'drc_hdrmodel_first', 'drc_hdrmodel_retune']

# Add data to the json and save it
for kk, item in enumerate(display_list):
    dataset = item[0].split('/')[-3]
    if dataset not in json_dict['pairs']:
        json_dict['pairs'][dataset] = []
    json_dict['pairs'][dataset].append(item)

json_folder = os.path.join(current_file_dir, 'json')
os.makedirs(json_folder, exist_ok=True)
with open(os.path.join(json_folder, '%s.json' % experiment_name), 'w') as f:
    json.dump(json_dict, f, indent=4)


subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)