########################################################################################################################
#######这是用于输出netlist整体打印信息的py程序
########################################################################################################################
import re
import sys
from fileinput import lineno
from types import new_class
import print_netlist
import os

# 新增：从TXT文件读取测试索引（每行一个整数）
def read_test_indices_from_txt(txt_path):
    """
    从TXT文件读取测试索引，每行一个整数，返回整数列表
    Args:
        txt_path: TXT文件路径
    Returns:
        list: 索引整数列表（过滤无效值）
    """
    test_indices = []
    try:
        with open(txt_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()  # 去除换行符、空格
                if not line:  # 跳过空行
                    continue
                try:
                    index = int(line)  # 转换为整数
                    test_indices.append(index)
                except ValueError:
                    print(f"⚠️ TXT文件中无效的索引值：{line}（跳过此行）")
        print(f"✅ 从 {txt_path} 读取到 {len(test_indices)} 个有效索引")
        return test_indices
    except FileNotFoundError:
        print(f"❌ 未找到TXT文件：{txt_path}")
        return []

#print_all
def print_all(input_file, output_file):
    print_netlist.print_module(input_file,output_file)
    #process_file_write(input_file,output_file)
    print_netlist.print_inputoutput(input_file,output_file)
    print_netlist.process_file_write_single(input_file,output_file)
    print_netlist.write_line_to_file(output_file, "\n")
    print_netlist.print_wire(input_file, output_file)
    print_netlist.write_line_to_file(output_file, "\n")
    print_netlist.print_netlist(input_file, output_file)
    print_netlist.write_line_to_file(output_file, "\n")
    print_netlist.write_line_to_file(output_file, "integer file;")
    print_netlist.write_line_to_file(output_file, "\n")
    print_netlist.write_line_to_file(output_file, "initial begin")
    content_1 ='''
file = $fopen("simulation_output.txt", "w");
if (file) begin
  $display("File opened successfully");
end else begin
  $display("Error opening file");
  $finish;
end
'''
    print_netlist.write_line_to_file(output_file, content_1)
    print_netlist.write_line_to_file(output_file, "\n")
    print_netlist.print_good(input_file, output_file)
    print_netlist.traverse_0(input_file, output_file)
    print_netlist.traverse_1(input_file, output_file)
    print_netlist.write_line_to_file(output_file, "\n")
    content_2 = '''
    #200;  
    $fclose(file); 
    $display("Simulation ended, file closed.");
    $finish;
    '''
    print_netlist.write_line_to_file(output_file, content_2)
    print_netlist.write_line_to_file(output_file, "\n")
    print_netlist.write_line_to_file(output_file, "end")
    print_netlist.write_line_to_file(output_file, "\n")
    print_netlist.write_line_to_file(output_file, "endmodule")

# print_all用于小电路的.v文件生成
# 因为是小电路因此不需要考虑分开，所有的信息都集总在一个.v文件中
#with open(r'test_main.v','a+',encoding='utf-8') as test:
#   test.truncate(0)
#print_all('mul_netlist_8.v','test_main.v')
#print_netlist.replace_to_0('test_main.v')


# 修改后的 print_hugenetlist，支持小批量测试
def print_hugenetlist(input_file,txt_path):
    netlist_name = './aes_netlist_'
    sign_list = print_netlist.collect_all_signal(input_file)
    print(f"当前 sign_list 总长度：{len(sign_list)}")  # 打印总长度，方便确认索引范围

    # 从TXT文件读取测试索引
    test_indices = read_test_indices_from_txt(txt_path)

    # 只遍历指定的测试索引
    for index in test_indices:
        # 检查索引是否有效（避免越界错误）
        if index < 0 or index >= len(sign_list):
            print(f"⚠️ 索引 {index} 超出 sign_list 范围（有效范围 0~{len(sign_list) - 1}），已跳过")
            continue

        element = sign_list[index]  # 获取当前索引对应的元素
        print(f"\n开始处理索引 {index}，元素：{element}")

        ############## 生成输出文件夹地址 ##############
        in_file_dir = netlist_name + f"{index}"
        file_path = os.path.join('print_aes_0', in_file_dir)
        os.makedirs(file_path, exist_ok=True)  # 创建文件夹（已存在则不报错）

        ############## 打印.v文件 ####################
        output_file = os.path.join(file_path, netlist_name + str(index) + '.v')
        with open(output_file, 'a') as file:
            file.truncate(0)  # 清空文件旧内容
            # 写入模块定义、输入输出、连线等网表信息
            print_netlist.print_module(input_file, output_file)
            print_netlist.print_inputoutput(input_file, output_file)
            print_netlist.process_file_write_single(input_file, output_file)
            print_netlist.write_line_to_file(output_file, "\n")
            print_netlist.print_wire(input_file, output_file)
            print_netlist.write_line_to_file(output_file, "\n")
            print_netlist.print_netlist(input_file, output_file)
            print_netlist.write_line_to_file(output_file, "\n")

            # 写入仿真相关代码（文件操作、初始化等）
            print_netlist.write_line_to_file(output_file, "integer file;")
            print_netlist.write_line_to_file(output_file, "\n")
            print_netlist.write_line_to_file(output_file, "initial begin")
            print_netlist.write_line_to_file(output_file, "\n")
            content_0 = f'    file = $fopen("simulation_output_{index}.txt", "w");'
            print_netlist.write_line_to_file(output_file, content_0)
            content_1 = '''
    if (file) begin
        $display("File opened successfully");
    end else begin
        $display("Error opening file");
        $finish;
    end
    '''
            print_netlist.write_line_to_file(output_file, content_1)
            print_netlist.write_line_to_file(output_file, "\n")

            # 写入信号遍历逻辑
            print_netlist.traverse_0_hugenetlist(input_file, output_file, element, index)
            #print_netlist.traverse_1_hugenetlist(input_file, output_file, element, index)
            print_netlist.write_line_to_file(output_file, "\n")

            # 写入仿真结束代码
            content_2 = '''
    #8000;  
    $fclose(file); 
    $display("Simulation ended, file closed.");
    $finish;
                    '''
            print_netlist.write_line_to_file(output_file, content_2)
            print_netlist.write_line_to_file(output_file, "\n")
            print_netlist.write_line_to_file(output_file, "end")
            print_netlist.write_line_to_file(output_file, "\n")
            print_netlist.write_line_to_file(output_file, "endmodule")

            # 替换文件中的特定内容
            print_netlist.replace_to_0(output_file, input_file)

        print(f"✅ 已生成 .v 文件：{output_file}")

        ############## 打印filelist.f文件 ##############
        file_list = os.path.join(file_path, 'filelist.f')
        with open(file_list, 'a') as file_1:
            file_1.truncate(0)  # 清空文件旧内容
            # 写入当前网表文件路径
            content_1 = f'{netlist_name}{index}.v'
            print_netlist.write_line_to_file(file_list, content_1)
            # 写入仿真依赖文件
            content_2 = '''
../../tb/smic13g.v
../../tb/test_bench_top.v
            '''
            print_netlist.write_line_to_file(file_list, content_2)

        print(f"✅ 已生成文件列表：{file_list}")

#print_good_huge
def print_good_huge(input_file):
    netlist_name = './aes_netlist_'
    in_file_dir = netlist_name + 'good'
    file_path = os.path.join('print_aes_good', in_file_dir)
    os.makedirs(file_path, exist_ok=True)
    ##############打印.v文件##############
    output_file = os.path.join(file_path, 'aes_netlist_' +'good'+ '.v')
    with open(output_file, 'a') as file:
        file.truncate(0)
        print_netlist.print_module(input_file, output_file)
        print_netlist.print_inputoutput(input_file, output_file)
        print_netlist.process_file_write_single(input_file, output_file)
        print_netlist.write_line_to_file(output_file, "\n")
        print_netlist.print_wire(input_file, output_file)
        print_netlist.write_line_to_file(output_file, "\n")
        print_netlist.print_netlist(input_file, output_file)
        print_netlist.write_line_to_file(output_file, "\n")
        print_netlist.write_line_to_file(output_file, "integer file;")
        print_netlist.write_line_to_file(output_file, "\n")
        print_netlist.write_line_to_file(output_file, "initial begin")
        print_netlist.write_line_to_file(output_file, "\n")
        content_0 = '    file = $fopen("simulation_output_' + 'good' + '.txt", "w");'
        print_netlist.write_line_to_file(output_file, content_0)
        content_1 = '''
        if (file) begin
            $display("File opened successfully");
        end else begin
            $display("Error opening file");
            $finish;
        end
        '''
        print_netlist.write_line_to_file(output_file, content_1)
        print_netlist.write_line_to_file(output_file, "\n")
        print_netlist.print_good(input_file, output_file)
        #print_netlist.traverse_0_hugenetlist(input_file, output_file, element, index)
        #print_netlist.traverse_1_hugenetlist(input_file, output_file,element,index)
        print_netlist.write_line_to_file(output_file, "\n")
        content_2 = '''
        #8000;  
        $fclose(file); 
        $display("Simulation ended, file closed.");
        $finish;
                        '''
        print_netlist.write_line_to_file(output_file, content_2)
        print_netlist.write_line_to_file(output_file, "\n")
        print_netlist.write_line_to_file(output_file, "end")
        print_netlist.write_line_to_file(output_file, "\n")
        print_netlist.write_line_to_file(output_file, "endmodule")
        print_netlist.replace_to_0(output_file,input_file)

        print("finish_the_file_for: " + 'good')  # 调用print_info打印信息

##############打印filelist.f文件##############

        file_list = os.path.join(file_path, 'filelist' + '.f')
        with open(file_list, 'a') as file_1:
            file_1.truncate(0)
            content_1 ='./aes_netlist_'+'good'+'.v'
            print_netlist.write_line_to_file(file_list, content_1)
            content_2 = '''
../../tb/smic13g.v
../../tb/test_bench_top.v
                        '''
            print_netlist.write_line_to_file(file_list, content_2)


# 调用函数，传入列表和输出文件夹作为参数
# 运行后需要检查的是延时（#10010）是否正确
# print_good_huege用于生成无故障样本的.v和filelist.f
# print_hugelist用于根据输入输出生成对应数量的.v和filelist.f
#print_good_huge('async_fifo_netlist_merge.v')
#print_hugenetlist('spi_drive_netlist_merge.v')
#print_hugenetlist('riscv_cpu_netlist_merge.v')
#print_hugenetlist('async_fifo_netlist_merge.v')
#print_good_huge('i2c_drive_netlist_merge.v')
#print_hugenetlist('i2c_drive_netlist_merge.v')
#print_good_huge('async_fifo_netlist_jiagu_1_4.v')
#print_hugenetlist('async_fifo_netlist_jiagu_1_4.v')
#print_good_huge('aes_merge.v')
print_hugenetlist('aes_merge.v','fault_list_aes.txt')