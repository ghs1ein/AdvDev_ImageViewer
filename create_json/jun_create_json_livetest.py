import json
import os
from glob import glob
from pathlib import Path
import subprocess
from helpers import create_symlink, filter_file_list


# metric = 'mae'
experiment_name = 'live_test_standardRGB2YUV_OP_HDR'
model_name = 'jun_HDR_retune_gui_20250804'
cameras = ['SiriusHDR', 'PolarisHDR', 'KaminoHDR', 'DenebHDR']  # 'P' is for P20, 'Sirius' is for Sirius
filter_str = ['HDR', 'HDROpt']
filter_folder = ["fromBoardRaw_cameraTuningPkg_['CustomCE', 'DisablePostMD', 'DisableChromaScale']_1me1s"]
filter_str_fpath = 'representative_captures.txt'
isfiltered = False
# max_rank_to_show = 5
# ROOT PATH where the data is stored

evk_root_path = '/hd2/data_hdr/evaluation/EVK/jun_HDR_retune_gui_20250804/CV2X'
camera_root_path = '/hd2/data/DRC_data'

current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
symlink_rel_path_camera = 'symlinks/root_%s/camera' % experiment_name
symlink_rel_path_evk = 'symlinks/root_%s/evk' % experiment_name
symlink_dst_camera = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path_camera)
symlink_dst_evk = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path_evk)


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
json_dict['columns'] = ['EVK original','EVK standardRGB2YUV OP','EVK DRC']
json_dict['root_path'] = [symlink_rel_path_evk, symlink_rel_path_evk, symlink_rel_path_evk]

# txt_list = unix_path = "/hd2/data_hdr/sanity_check/similar_raw_test_to_training/ssg/fail_cases_2050808.txt"
# filter_list = [line.strip() for line in open(txt_list) if line.strip()]
for camera in cameras:
    camera = 'RawCapture%s' % camera
    # _contains = lambda path_str: any([True for i in filter_str if i in path_str])
    _filter_list = lambda path_list, _root: [str(i.relative_to(_root)) for i in path_list]  # if _contains(str(i))]

    camera_path = os.path.join(symlink_dst_camera, camera)
    # camera_image_list = _filter_list(Path(camera_path).rglob('*/snap.jpg'), symlink_dst_camera)

    camera_image_list = [str(i.relative_to(symlink_dst_camera)) for i in Path(camera_path).rglob('*/snap.jpg')]
    camera_image_list = filter_file_list(camera_image_list, filter_str, keep=True)
    if isfiltered:
        camera_image_list = filter_file_list(camera_image_list, filter_str_fpath, keep=True)
    camera_image_list = sorted(camera_image_list)
    model_drc_list = [str(Path(path).parent / ('drc_%s.jpg' % model_name)) for path in camera_image_list]
    log2hist_list = [str(Path(path).parent / 'input_hist.jpg') for path in camera_image_list]
    exp_hist_list = [str(Path(path).parent / 'exp_hist.jpg') for path in camera_image_list]

    evk_path = os.path.join(symlink_dst_evk, camera)
    # evk_image_list = _filter_list(Path(evk_path).rglob('*/board_output_postMDOFF_CustomCE.jpg'), symlink_dst_evk)
    evk_image_list = [str(i.relative_to(symlink_dst_evk)) for i in Path(evk_path).rglob('*/board_output_postMDOFF_CustomCE.jpg')]
    evk_image_list = filter_file_list(evk_image_list, filter_str, keep=True)
    evk_image_list = filter_file_list(evk_image_list, filter_folder, keep=True)
    if isfiltered:
        evk_image_list = filter_file_list(evk_image_list, filter_str_fpath, keep=True)
    evk_image_list = sorted(evk_image_list)
    boost_table_list = [[str(f) for f in Path(os.path.join(evk_root_path, path)).parent.glob('boost_table_comparison_logbase*.jpg')] for path in evk_image_list]
    boost_table_list = [str(Path(p[0]).relative_to(evk_root_path)) for p in boost_table_list]
    assert len(boost_table_list) == len(evk_image_list)
    # boost_table_list = [str(list((Path(path).parent).glob('boost_table_comparison_logbase*.jpg'))) for path in evk_image_list]
    # evk_drc_list = [str(Path(path).parent / 'drc_comparison_logbase*.jpg') for path in evk_image_list]
    evk_drc_list = [[str(f) for f in Path(os.path.join(evk_root_path, path)).parent.glob('drc_comparison_logbase*.jpg')] for path in evk_image_list]
    evk_drc_list = [str(Path(p[0]).relative_to(evk_root_path)) for p in evk_drc_list]
    assert len(evk_drc_list) == len(evk_image_list)
    

    evk_rgb2yuv_image_list = [
    path.replace(
        "fromBoardRaw_cameraTuningPkg_['CustomCE', 'DisablePostMD', 'DisableChromaScale']_1me1s",
        "fromBoardRaw_cameraTuningPkg_['DisablePostMD', 'CustomCE', 'RemoveGains']_1me1s"
    ) #if 'jun_HDR_retune_gui_20250804' in path and 'SE' in path else path
    for path in evk_image_list
]

    rows = list(zip(evk_image_list, evk_rgb2yuv_image_list, evk_drc_list))

    json_dict['pairs'][camera] = rows

output_fname = 'json/jun_%s.json' % experiment_name if not isfiltered else 'json/jun_%s.json' % experiment_name
with open(os.path.join(current_file_dir, output_fname), 'w') as f:
    json.dump(json_dict, f, indent=4)
    
subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)