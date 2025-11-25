import json
import os
from pathlib import Path
import warnings
import subprocess


current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

experiment_name = f'ssg_evk_tune_20250804_vs_20250427'
# ROOT PATH where the data is stored
root_path = os.path.join('/hd2/data_hdr/evaluation')
model = ['jun_HDR_noSG_noROI_20241014', 'jun_HDR_retune_gui_20250804', 'ssg_HDR_retune_gui_20250827', 'ssg_HDR_retune_gui_20250827_fixval_20250905']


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

# image_path_list_old_model_manual_evk = glob(os.path.join(root_path, 'EVK', model[0], '*/*/*/*board_output_likecamera_AI_False_postMDOFF.jpg')) #evk model 0
image_path_list_old_model_manual_evk = Path(os.path.join(root_path, 'EVK', model[0])).glob('*/*/*/*board_output_likecamera_AI_False_postMDOFF.jpg')
image_path_list_old_model_manual_evk = [str(Path(d).relative_to(root_path)) for d in image_path_list_old_model_manual_evk]

image_path_list_old_model_evk = [path.replace('board_output_likecamera_AI_False_postMDOFF', 'board_output_postMDOFF_CustomCE') for path in image_path_list_old_model_manual_evk]

# image_path_list_old_model_manual_evk = sorted([path.replace(root_path, '') for path in image_path_list_old_model_manual_evk])
# image_path_list_old_model_evk = [path.replace('board_output_likecamera_AI_False_postMDOFF', 'board_output_postMDOFF_CustomCE') for path in image_path_list_old_model_manual_evk] # evk model 0
image_path_list_new_model_manual_evk = [path.replace(model[0], model[1]) for path in image_path_list_old_model_manual_evk]
image_path_list_new_model_evk = [path.replace(model[0], model[1]) for path in image_path_list_old_model_evk] #evk model 1

image_path_list_new_retuned_model_manual_evk = [path.replace(model[1], model[2]) for path in image_path_list_new_model_manual_evk]
image_path_list_new_retuned_model_manual_evk = [path.replace("['CustomCE', 'DisablePostMD', 'DisableChromaScale']", "['DisablePostMD', 'CustomCE']") for path in image_path_list_new_retuned_model_manual_evk]

image_path_list_new_retuned_model_evk = [path.replace(model[1], model[2]) for path in image_path_list_new_model_evk] #evk model 1
image_path_list_new_retuned_model_evk = [path.replace("['CustomCE', 'DisablePostMD', 'DisableChromaScale']", "['DisablePostMD', 'CustomCE']") for path in image_path_list_new_retuned_model_evk] #evk model 1

image_path_list_new_retuned_model_fixedval_evk = [path.replace(model[2], model[3]) for path in image_path_list_new_retuned_model_evk] #evk model 1
# image_path_list_new_retuned_model_fixedval_evk = [path.replace("['CustomCE', 'DisablePostMD', 'DisableChromaScale']", "['DisablePostMD', 'CustomCE']") for path in image_path_list_new_retuned_model_fixedval_evk] #evk model 1


# Use the right path for SE data in new model
image_path_list_new_model_manual_evk = [
    path.replace(
        "fromBoardRaw_cameraTuningPkg_['CustomCE', 'DisablePostMD', 'DisableChromaScale']_1me1s",
        "fromBoardRaw_cameraTuningPkg_['DisablePostMD', 'CustomCE']_1me1s"
    ) if 'jun_HDR_retune_gui_20250804' in path and 'SE' in path else path
    for path in image_path_list_new_model_manual_evk
]
image_path_list_new_model_evk = [
    path.replace(
        "fromBoardRaw_cameraTuningPkg_['CustomCE', 'DisablePostMD', 'DisableChromaScale']_1me1s",
        "fromBoardRaw_cameraTuningPkg_['DisablePostMD', 'CustomCE']_1me1s"
    ) if 'jun_HDR_retune_gui_20250804' in path and 'SE' in path else path
    for path in image_path_list_new_model_evk
]

# Use the right path for new model
image_path_list_new_model_manual_evk = [
    path.replace(
        'jun_HDR_retune_gui_20250804',
        'jun_HDR_retune_gui_20250804/CV2X'
    ) if 'jun_HDR_retune_gui_20250804' in path else path
    for path in image_path_list_new_model_manual_evk
]
image_path_list_new_model_evk = [
    path.replace(
        'jun_HDR_retune_gui_20250804',
        'jun_HDR_retune_gui_20250804/CV2X'
    ) if 'jun_HDR_retune_gui_20250804' in path else path
    for path in image_path_list_new_model_evk
]
##### TO BE PREPARED BY USER END #####

# Create the structure for the json. Do not change unless you know what you are doing

json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
# zip them in order of columns
display_list = zip(image_path_list_new_model_manual_evk, image_path_list_old_model_evk, image_path_list_new_model_evk, image_path_list_new_retuned_model_evk, image_path_list_new_retuned_model_fixedval_evk)
json_dict['root_path'] = [symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path, symlink_rel_path]
json_dict['columns'] = ['likecamera EVK', 'Old model EVK', 'New model EVK', 'New model retuned EVK', 'New model retuned fixedval EVK']

# Add data to the json and save it
for kk, item in enumerate(display_list):
    dataset = item[0].split('/')[-4]
    if dataset not in json_dict['pairs']:
        json_dict['pairs'][dataset] = []
    json_dict['pairs'][dataset].append(item)

json_folder = os.path.join(current_file_dir, 'json')
os.makedirs(json_folder, exist_ok=True)
with open(os.path.join(json_folder, '%s.json' % experiment_name), 'w') as f:
    json.dump(json_dict, f, indent=4)


subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)