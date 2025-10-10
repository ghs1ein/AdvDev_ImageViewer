import json
import os
from glob import glob
from pathlib import Path
import warnings
import subprocess


# metric = 'mae'
experiment_name = 'live_test_results'
model_name = 'jun_HDR_retune_gui_20250804'
cameras = ['Sirius', 'Polaris']  # 'P' is for P20, 'Sirius' is for Sirius
filter_str = ['HDR_edr', 'HDR_odr', 'HDR_mo']
# max_rank_to_show = 5
# ROOT PATH where the data is stored

evk_root_path = '/hd2/data_hdr/evaluation/EVK/jun_HDR_retune_gui_20250804/CV2X'
camera_root_path = '/hd2/data/DRC_test_Oct2025'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
symlink_rel_path_camera = 'symlinks/root_%s/camera' % experiment_name
symlink_rel_path_evk = 'symlinks/root_%s/evk' % experiment_name
symlink_dst_camera = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path_camera)
symlink_dst_evk = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path_evk)


def create_symlink(src, dst):
    if not os.path.exists(os.path.join(current_file_dir, dst)):
        os.symlink(src, os.path.join(current_file_dir, dst))
    else:
        warnings.warn('Symbolic link already exists in %s. To overwrite, remove the old one first, else ignore.' % dst)
        # raise FileExistsError('Symbolic link already exists in %s' % dst)


def get_data_from_json(json_file):
    with open(json_file, 'r') as f:
        data = json.load(f)
    return data

def create_current_exp_symlink():
    symlink_dst_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'symlinks', 'root_%s' % experiment_name)
    os.makedirs(symlink_dst_root, exist_ok=True)
    create_symlink(camera_root_path, symlink_dst_camera)
    create_symlink(evk_root_path, symlink_dst_evk)


create_current_exp_symlink()
##### TO BE PREPARED BY USER #####
json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
json_dict['columns'] = ['Camera OP', 'EVK OP','log2hist', 'Model DRC', 'EVK DRC', 'Exposure hist', 'Boost Table']
json_dict['root_path'] = [symlink_rel_path_camera, symlink_rel_path_evk, symlink_rel_path_camera, symlink_rel_path_camera, symlink_rel_path_evk, symlink_rel_path_camera, symlink_rel_path_evk]

# txt_list = unix_path = "/hd2/data_hdr/sanity_check/similar_raw_test_to_training/ssg/fail_cases_2050808.txt"
# filter_list = [line.strip() for line in open(txt_list) if line.strip()]
for camera in cameras:
    camera = 'RawCapture%s' % camera
    _contains = lambda path_str: any([True for i in filter_str if i in path_str])
    _filter_list = lambda path_list, _root: [str(i.relative_to(_root)) for i in path_list if _contains(str(i))]
    _relative_path = lambda path, _root: path.relative_to(_root) 

    camera_path = os.path.join(symlink_dst_camera, camera)
    camera_image_list = _filter_list(Path(camera_path).rglob('*/snap.jpg'), symlink_dst_camera)

    model_drc_list = [str(Path(path).parent / ('drc_%s.jpg' % model_name)) for path in camera_image_list]
    log2hist_list = [str(Path(path).parent / 'input_hist.jpg') for path in camera_image_list]
    exp_hist_list = [str(Path(path).parent / 'exp_hist.jpg') for path in camera_image_list]

    evk_path = os.path.join(symlink_dst_evk, camera)
    evk_image_list = _filter_list(Path(evk_path).rglob('*/board_output_postMDOFF_CustomCE.jpg'), symlink_dst_evk)
    boost_table_list = [str(Path(path).parent / 'boost_table_comparison_logbase16.0.jpg') for path in evk_image_list]
    evk_drc_list = [str(Path(path).parent / 'drc_comparison_logbase16.0.jpg') for path in evk_image_list]

    rows = list(zip(camera_image_list, evk_image_list, log2hist_list, model_drc_list, evk_drc_list, exp_hist_list, boost_table_list))

    json_dict['pairs'][camera] = rows

with open(os.path.join(current_file_dir, 'json/ssg_%s.json' % experiment_name), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)