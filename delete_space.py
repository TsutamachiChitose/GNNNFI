import os

# 获取当前文件夹路径
folder_path = os.getcwd()

# 获取当前文件夹下所有txt文件
txt_files = [file for file in os.listdir(folder_path) if file.endswith('.txt')]


