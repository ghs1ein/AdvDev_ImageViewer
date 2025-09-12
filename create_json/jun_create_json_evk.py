import json
import os
from glob import glob
import warnings
import subprocess


current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

experiment_name = f'jun_evk_vs_softpipe_AI0'
# ROOT PATH where the data is stored
root_path = os.path.join('/hd2/data_hdr/evaluation')
folders = ['soft_imagepipe', 'EVK']
model = ['jun_HDR_noSG_noROI_20241014', 'jun_HDR_retune_gui_20250804']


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
#image_path_list_3 = [path.replace('manual', 'model_PostBLC_m4_sm2.5') for path in image_path_list_1]
#drc_path_list_1 = [path.replace('manual_avg', 'drc') for path in image_path_list_1]
#hist_path_list_1 = [path.replace('5_drc', '5_avg_image_hist') for path in drc_path_list_1]

image_path_list_old_model_manual_evk = glob(os.path.join(root_path, folders[1], model[0], '*/*/*/*board_output_likecamera_AI_False_postMDOFF.jpg')) #evk model 0
image_path_list_old_model_manual_evk = sorted([path.replace(root_path, '') for path in image_path_list_old_model_manual_evk])
image_path_list_old_model_evk = [path.replace('board_output_likecamera_AI_False_postMDOFF', 'board_output_postMDOFF_CustomCE') for path in image_path_list_old_model_manual_evk] # evk model 0
#drc_path_list_2 = [path.replace(folders[0], folders[1]) for path in drc_path_list_1]
#hist_path_list_2 = [path.replace('5_drc', '5_avg_image_hist') for path in drc_path_list_2]
image_path_list_new_model_manual_evk = [path.replace(model[0], model[1]) for path in image_path_list_old_model_manual_evk]

image_path_list_old_model_manual_softpipe = [path.replace(folders[1], folders[0]) for path in image_path_list_old_model_manual_evk] # softpipe model 0
string_to_remove = "fromBoardRaw_cameraTuningPkg_['CustomCE', 'DisablePostMD', 'DisableChromaScale']_1me1s"
image_path_list_old_model_manual_softpipe = [p.split(string_to_remove)[0] for p in image_path_list_old_model_manual_softpipe]
image_path_list_old_model_manual_softpipe = [glob(os.path.join(root_path+p, '*manual_avg.jpg')) for p in image_path_list_old_model_manual_softpipe]
image_path_list_old_model_manual_softpipe = [path[0].replace(root_path, '') for path in image_path_list_old_model_manual_softpipe]
image_path_list_old_model_softpipe = [path.replace('manual', 'model') for path in image_path_list_old_model_manual_softpipe] # softpipe model 0

image_path_list_new_model_softpipe = [path.replace(model[0], model[1]) for path in image_path_list_old_model_softpipe] # softpipe model 1
image_path_list_new_model_evk = [path.replace(model[0], model[1]) for path in image_path_list_old_model_evk] #evk model 1

# #########################################
# # Filter image_path_list_1 to keep only items that have a corresponding file in image_path_list_2

# # Create a set of basenames from image_path_list_2 for fast lookup
# image_path_set_3 = [p.split('/')[-3] for p in image_path_list_3]

# # Filter image_path_list_1 and all dependent lists accordingly
# filtered_indices = [i for i, p in enumerate(image_path_list_1) if p.split('/')[-2] in image_path_set_3]

# image_path_list_1 = [image_path_list_1[i] for i in filtered_indices]
# image_path_list_2 = [image_path_list_2[i] for i in filtered_indices]

# image_path_list_5 = [path.replace(model[0], model[1]) for path in image_path_list_2]

##### TO BE PREPARED BY USER END #####

# Create the structure for the json. Do not change unless you know what you are doing

json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
# zip them in order of columns
display_list = zip(image_path_list_old_model_manual_softpipe, image_path_list_new_model_manual_evk, image_path_list_old_model_softpipe, image_path_list_old_model_evk, image_path_list_new_model_softpipe, image_path_list_new_model_evk)
json_dict['root_path'] = [symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path]
json_dict['columns'] = ['manual_softpipe', 'likecamera_evk', 'hdrmodel_first_softpipe', 'hdrmodel_first_evk', 'hdrmodel_retune_softpipe', 'hdrmodel_retune_evk']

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