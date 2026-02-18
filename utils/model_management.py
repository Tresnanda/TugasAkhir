import os
import shutil
from datetime import datetime
import streamlit as st


def get_model_info():
    from config import (
        ASPECT_MODEL_PATH,
        SENTIMENT_MODEL_PATH,
        FASTTEXT_MODEL_PATH,
        LABEL_ENCODER_PATH
    )
    
    model_files = {
        'Aspect Model': ASPECT_MODEL_PATH,
        'Sentiment Model': SENTIMENT_MODEL_PATH,
        'FastText Model': FASTTEXT_MODEL_PATH,
        'Label Encoder': LABEL_ENCODER_PATH
    }
    
    info = []
    for name, path in model_files.items():
        if os.path.exists(path):
            size_mb = os.path.getsize(path) / (1024 * 1024)
            modified = datetime.fromtimestamp(os.path.getmtime(path))
            info.append({
                'Model': name,
                'File': os.path.basename(path),
                'Size (MB)': f"{size_mb:.2f}",
                'Last Modified': modified.strftime('%Y-%m-%d %H:%M:%S')
            })
        else:
            info.append({
                'Model': name,
                'File': os.path.basename(path),
                'Size (MB)': 'N/A',
                'Last Modified': 'Not found'
            })
    
    return info


def backup_model(model_path, backup_dir='model_backups'):

    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = os.path.basename(model_path)
    backup_filename = f"{os.path.splitext(filename)[0]}_{timestamp}{os.path.splitext(filename)[1]}"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    shutil.copy2(model_path, backup_path)
    return backup_path


def validate_model_file(uploaded_file, expected_extension):

    if uploaded_file is None:
        return False, "No file uploaded"
    
    filename = uploaded_file.name
    if not filename.endswith(expected_extension):
        return False, f"File must have {expected_extension} extension"
    
    file_size_mb = uploaded_file.size / (1024 * 1024)
    if file_size_mb > 500:
        return False, f"File too large: {file_size_mb:.2f}MB (max 500MB)"
    
    return True, "Valid"


def update_model(uploaded_file, target_path, backup=True):

    try:
        if backup and os.path.exists(target_path):
            backup_path = backup_model(target_path)
            backup_msg = f"Backed up to: {backup_path}"
        else:
            backup_msg = "No backup created"
        
        with open(target_path, 'wb') as f:
            f.write(uploaded_file.getbuffer())
        
        return True, f"Model updated successfully. {backup_msg}"
    
    except Exception as e:
        return False, f"Error updating model: {str(e)}"


def list_backups(backup_dir='model_backups'):

    if not os.path.exists(backup_dir):
        return []
    
    backups = []
    for filename in os.listdir(backup_dir):
        filepath = os.path.join(backup_dir, filename)
        if os.path.isfile(filepath):
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            modified = datetime.fromtimestamp(os.path.getmtime(filepath))
            backups.append({
                'File': filename,
                'Size (MB)': f"{size_mb:.2f}",
                'Created': modified.strftime('%Y-%m-%d %H:%M:%S'),
                'Path': filepath
            })
    
    backups.sort(key=lambda x: x['Created'], reverse=True)
    return backups


def restore_backup(backup_path, target_path):

    try:
        if os.path.exists(target_path):
            temp_backup = backup_model(target_path)
            
        shutil.copy2(backup_path, target_path)
        
        return True, f"Model restored successfully from {os.path.basename(backup_path)}"
    
    except Exception as e:
        return False, f"Error restoring model: {str(e)}"
