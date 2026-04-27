########################################################################################################################
#######这是用于输出netlist整体打印信息的py程序
########################################################################################################################
import re
import print_netlist
import os

#print_all
# print_all用于小电路的.v文件生成
# 因为是小电路因此不需要考虑分开，所有的信息都集总在一个.v文件中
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


#print_hugenetlist
# 调用函数，传入列表和输出文件夹作为参数
# 运行后需要检查的是延时（#10010）是否正确
# print_good_huege用于生成无故障样本的.v和filelist.f
# print_hugelist用于根据输入输出生成对应数量的.v和filelist.f
def print_hugenetlist(input_file,num):
    circult_name = os.path.splitext(input_file)[0]
    sign_list = print_netlist.collect_all_signal(input_file)
    for index, element in enumerate(sign_list):


        ##############生成正确的输出文件夹地址##############
        ##2级文件夹##
        in_file_dir = f"{circult_name}"+"_"+f"{index}"
        ################
        ################
        ################
        ################
        ##1级文件夹##
        if(num == 0):
            file_path = os.path.join(f"{circult_name}"+"_"+"0", in_file_dir)
        else:
            file_path = os.path.join(f"{circult_name}" + "_" + "1", in_file_dir)
        os.makedirs(file_path, exist_ok=True)
        ################
        ################
        ################
        ################
        ##############打印.v文件#########################
        ##verilog文件名##
        output_file = os.path.join(file_path, f"{circult_name}"+"_"+str(index) + '.v')
        ################
        ################
        ################
        ################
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
            content_0 = '    file = $fopen("simulation_output_'+str(index)+'.txt", "w");'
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

            ## force 0或者force 1的选择
            #print_netlist.traverse_0_hugenetlist(input_file, output_file,element,index)
            #print_netlist.traverse_1_hugenetlist(input_file, output_file,element,index)
            if (num == 0):
                print_netlist.traverse_0_hugenetlist(input_file, output_file,element,index)
            else:
                print_netlist.traverse_1_hugenetlist(input_file, output_file,element,index)


            print_netlist.write_line_to_file(output_file, "\n")
            content_2 = '''
    #1000;  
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

            print("finish_the_file_for: " + element)  # 调用print_info打印信息

        ##############打印filelist.f文件##############

        file_list = os.path.join(file_path, 'filelist' + '.f')
        with open(file_list, 'a') as file_1:
            file_1.truncate(0)
            ##verilog文件名##
            ################
            ################
            ################
            #content_1 ='./data_netlist_absval_'+str(index)+'.v'
            content_1 = './'+f"{circult_name}" + "_"+str(index)+'.v'
            ################
            ################
            ################
            ################
            print_netlist.write_line_to_file(file_list, content_1)
            content_2 = '''
../../tb/smic13g.v
../../tb/print_tb.v
            '''
            print_netlist.write_line_to_file(file_list, content_2)


#print_good_huge
def print_good_huge(input_file):
    circult_name = os.path.splitext(input_file)[0]
    in_file_dir = f"{circult_name}"+"_"+"good"

    file_path = os.path.join( f"{circult_name}"+"_"+"good", in_file_dir)
    os.makedirs(file_path, exist_ok=True)
    ##############打印.v文件##############
    output_file = os.path.join(file_path,  f"{circult_name}"+"_"+"good"+ '.v')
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
        print_netlist.write_line_to_file(output_file, "\n")
        content_2 = '''
        #1000;  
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
            #content_1 ='./fifo_jiagu_netlist_'+'good'+'.v'
            content_1 = './' + f"{circult_name}" + "_" +"good" + '.v'
            print_netlist.write_line_to_file(file_list, content_1)
            content_2 = '''
../../tb/smic13g.v
../../tb/print_tb.v
                        '''
            print_netlist.write_line_to_file(file_list, content_2)





#print_netlist.preprocess_verilog_file_new("data_rtl_netlist.v","data_rtl_netlist_temp.v")
#print_netlist.merge_lines('data_rtl_netlist_temp.v','data_rtl_netlist_merge.v')
#print_netlist.find_unique_elements('data_rtl_netlist_merge.v','net_number.log')
#print_netlist.find_unique_cell_elements('data_rtl_netlist_merge.v','cell_number.log')
#print_hugenetlist('data_rtl_netlist_merge.v',0)
#print_hugenetlist('data_rtl_netlist_merge.v',1)
#print_good_huge('data_rtl_netlist_merge.v')




















