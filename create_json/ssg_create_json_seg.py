import json
import os
from glob import glob
import warnings
import subprocess


experiment_name = 'seg_evgdata_SE'
# ROOT PATH where the data is stored
root_path = '/hd2/data_hdr/segmentation/data/from_evgeny/'
current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def create_symlink(src, dst):
    if not os.path.exists(os.path.join(current_file_dir, dst)):
        os.symlink(src, os.path.join(current_file_dir, dst))
    else:
        warnings.warn('Symbolic link already exists in %s. To overwrite, remove the old one first, else ignore.' % dst)
        # raise FileExistsError('Symbolic link already exists in %s' % dst)

def _change_name(fname, new_string):
    splitted = fname.split('/')
    splitted[-1] = new_string
    new_fname = os.path.join(*splitted)
    return new_fname


symlink_dst_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'symlinks')
os.makedirs(symlink_dst_root, exist_ok=True)
symlink_rel_path = 'symlinks/root_%s' % experiment_name
symlink_dst = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path)
create_symlink(root_path, symlink_dst)

##### TO BE PREPARED BY USER #####

# Create list for first column of the table in order of rows
drc_path_list_noseg_full = glob(os.path.join(root_path, '/hd2/data_hdr/segmentation/data/from_evgeny/*x/model*/out_noseg/*/*fig.png'))
drc_path_list_noseg = [path.replace(root_path, '') for path in drc_path_list_noseg_full]
image_path_list_noseg = [_change_name(path, 'Merged_DRC.jpg') for path in drc_path_list_noseg]

drc_path_list_alg2 = [path.replace('out_noseg/', 'out_seg_alg2/') for path in drc_path_list_noseg]
image_path_list_alg2 = [_change_name(path, 'Merged_DRC.jpg') for path in drc_path_list_alg2]

drc_path_list_alg7_33 = [path.replace('out_noseg/', 'out_seg_alg7-33/') for path in drc_path_list_noseg]
image_path_list_alg7_33 = [_change_name(path, 'Merged_DRC.jpg') for path in drc_path_list_alg7_33]

drc_path_list_alg7_25 = [path.replace('out_noseg/', 'out_seg_alg7-25/') for path in drc_path_list_noseg]
image_path_list_alg7_25 = [_change_name(path, 'Merged_DRC.jpg') for path in drc_path_list_alg7_25]


# image_path_list_mask = [_change_name(path, 'Mask.jpg') for path in drc_path_list_seg]
# image_path_list_invmask = [_change_name(path, 'Inverse mask.jpg') for path in drc_path_list_seg]

##### TO BE PREPARED BY USER END #####

# Create the structure for the json. Do not change unless you know what you are doing
json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
# zip them in order of columns
display_list = zip(image_path_list_noseg, image_path_list_alg2, image_path_list_alg7_33, image_path_list_alg7_25, drc_path_list_noseg, drc_path_list_alg2, drc_path_list_alg7_33, drc_path_list_alg7_25)
json_dict['root_path'] = [symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path]
json_dict['columns'] = ['Without Segmentation', 'With Segmentation alg2','With Segmentation alg7-33', 'With Segmentation alg7-25', 'DRC No Segment', 'DRC Segment alg2', 'DRC Segment alg7-33', 'DRC Segment alg7-25']

# Add data to the json and save it
for kk, item in enumerate(display_list):
    dataset = item[0].split('/')[-4]
    if dataset not in json_dict['pairs']:
        json_dict['pairs'][dataset] = []
    json_dict['pairs'][dataset].append(item)

with open(os.path.join(current_file_dir, 'json/%s.json' % experiment_name), 'w') as f:
    json.dump(json_dict, f, indent=4)

subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)