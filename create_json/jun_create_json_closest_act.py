import json
import os
from glob import glob
from pathlib import Path
import warnings
import subprocess


metric = 'mae'
similarity_feature = 'histogram_pwpb'
experiment_name = 'filterd_closest_%s_%s_rel_se' % (similarity_feature, metric)
model_name = 'jun_HDR_retune_gui_20250804'
threshold = 0.3
max_rank_to_show = 5
json_file = 'similar_act_pwpb_filtered_data.json'
tm_ext = 'png'
# ROOT PATH where the data is stored

graph_root_path = '/hd2/data_hdr/sanity_check/similar_raw_test_to_training/total_N_similar_preds_%s_%s_%s_rank%s_rel_20251203/%s' % (similarity_feature, metric, threshold, max_rank_to_show, model_name)
evaluation_root_path = '/hd2/data_hdr/evaluation/soft_imagepipe/%s' % model_name
training_root_path =  '/hd2/data_hdr/generated/generated_log_hmf_vin_ltm_cfa/single_exposure/20250324_omsim'
current_file_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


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


symlink_dst_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'symlinks', 'root_%s' % experiment_name)
os.makedirs(symlink_dst_root, exist_ok=True)

symlink_rel_path_graphs = 'symlinks/root_%s/graphs' % experiment_name
symlink_dst_graphs = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path_graphs)
create_symlink(graph_root_path, symlink_dst_graphs)

symlink_rel_path_eval_imgs = 'symlinks/root_%s/eval_imgs' % experiment_name
symlink_dst_eval_imgs = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path_eval_imgs)
create_symlink(evaluation_root_path, symlink_dst_eval_imgs)

symlink_rel_path_tr_imgs = 'symlinks/root_%s/tr_imgs' % experiment_name
symlink_dst_tr_imgs = os.path.join(os.path.dirname(os.path.dirname(__file__)), symlink_rel_path_tr_imgs)
create_symlink(training_root_path, symlink_dst_tr_imgs)

##### TO BE PREPARED BY USER #####
json_dict = {'columns':[],
             'root_path': [],
             'pairs': {}
            }
json_dict['columns'] = ['Query Image', 'Rank 1','Rank 2', 'Rank 3', 'Rank 4', 'Rank 5', 'Activations', 'Histograms', 'Histogram PWPB filtered']
json_dict['root_path'] = [symlink_rel_path_eval_imgs] + [symlink_rel_path_tr_imgs] * 5 + [symlink_rel_path_graphs] * 3

txt_list = unix_path = "/hd2/data_hdr/sanity_check/similar_raw_test_to_training/total_N_similar_hidden1Act_drcs_preds_20251127_mae_0.3_rel/fail_cases_20251127.txt"
filter_list = [line.strip() for line in open(txt_list) if line.strip()]

# tab_list = [p.name for p in Path(root_path).glob('RawCapture*')]
json_list = Path(graph_root_path).rglob(json_file)
for json_file in json_list:
    img_src_camera = json_file.parts[-2]
    json_dict['pairs'][img_src_camera] = []
    data = get_data_from_json(json_file)
    for q_img, details in data.items():
        if q_img.split('/')[-1] not in filter_list:
            continue
        q_img_path_1 = list(Path(evaluation_root_path).glob(os.path.join(q_img, '*_model.jpg')))
        q_img_path_2 = list(Path(evaluation_root_path).glob(os.path.join(q_img, '*_model_avg.jpg')))
        q_img_path = q_img_path_1 or q_img_path_2
        if not q_img_path:
            print(f"Warning: No image found for {q_img}")
            break
        img_name = q_img.split('/')[-1]
        rank_top_in_order_abs = [d.replace('data.mat', f'tm.{tm_ext}') for d in details['similar_act_filenames'][:max_rank_to_show]]
        rank_top_in_order = [str(Path(d).relative_to(training_root_path)) for d in rank_top_in_order_abs]
        # Pad with empty strings if not enough results
        if len(rank_top_in_order) < max_rank_to_show:
            rank_top_in_order += [''] * (max_rank_to_show - len(rank_top_in_order))
        query_img_analysis_name_part = os.path.join(graph_root_path, q_img) + '*'
        graphs = Path(graph_root_path).glob(q_img + '*')
        for graph in graphs:
            if '_act.' in str(graph):
                act = str(graph.relative_to(graph_root_path))
            elif '_drc.' in str(graph):
                drc = str(graph.relative_to(graph_root_path))
            elif '_pwpb_th_' in str(graph):
                hist_filtered = str(graph.relative_to(graph_root_path))
            else:
                hist = str(graph.relative_to(graph_root_path))
        row = [str(q_img_path[0].relative_to(evaluation_root_path))] + rank_top_in_order + [act, hist, hist_filtered]
        json_dict['pairs'][img_src_camera].append(row)

with open(os.path.join(current_file_dir, 'json/jun_%s.json' % experiment_name), 'w') as f:
    json.dump(json_dict, f, indent=4)

subprocess.run("ls %s/json > %s/json_list.txt" % (current_file_dir, current_file_dir), shell=True, capture_output=True, text=True)