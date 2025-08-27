import json
import os
from glob import glob
import warnings
import subprocess


experiment_name = 'hdr_model_for_SE_all'
# ROOT PATH where the data is stored
root_path = '/hd2/data_hdr/evaluation/NNmodel/hdr'
current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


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
drc_path_list_1 = glob(os.path.join(root_path, 'jun_HDR_*/*/*/*/*_drc.jpg'))
drc_path_list_1 = [path.replace(root_path, '') for path in drc_path_list_1]
image_path_list_1 = [path.replace('_drc.jpg', '_tm_pure_wb.png') for path in drc_path_list_1]
image_name_list_1 = [os.path.join(*path.split('/')[-3:])[:-7] for path in image_path_list_1]

drc_path_list_2 = glob(os.path.join(root_path, 'jun_HDR_w*/*/*/*/*_drc.jpg'))
drc_path_list_2 = [path.replace(root_path, '') for path in drc_path_list_2]
image_path_list_2 = [path.replace('_drc.jpg', '_tm_pure_wb.png') for path in drc_path_list_2]
image_name_list_2 = [os.path.join(*path.split('/')[-3:])[:-7] for path in image_path_list_2]

drc_path_list_3 = glob(os.path.join(root_path, 'jun_HDR_S*/*/*/*/*_drc.jpg'))
drc_path_list_3 = [path.replace(root_path, '') for path in drc_path_list_3]
image_path_list_3 = [path.replace('_drc.jpg', '_tm_pure_wb.png') for path in drc_path_list_3]
image_name_list_3 = [os.path.join(*path.split('/')[-3:])[:-7] for path in image_path_list_3]

##### TO BE PREPARED BY USER END #####

# Create the structure for the json. Do not change unless you know what you are doing
# key of 'pairs' will be the different viewing tabs
json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
# zip them in order of columns
display_list = zip(image_path_list_1, drc_path_list_1, image_path_list_2, drc_path_list_2, image_path_list_3, drc_path_list_3)
json_dict['root_path'] = [symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path]
json_dict['columns'] = ['exp_1', 'drc_1', 'exp_2', 'drc_2', 'exp_3', 'drc_3']

# Add data to the json and save it
for kk, item in enumerate(display_list):
    dataset = item[0].split('/')[-3]
    if dataset not in json_dict['pairs']:
        json_dict['pairs'][dataset] = []
    json_dict['pairs'][dataset].append(item)

with open(os.path.join(current_file_dir, '%s.json' % experiment_name), 'w') as f:
    json.dump(json_dict, f, indent=4)

subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)