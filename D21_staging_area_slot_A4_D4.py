from opentrons import protocol_api

metadata = {
    "protocolName": "D21:Staging area slots拓展槽",
    "author": "Your Name"
}#都是字典类型

requirements = {
    "robotType": "Flex",
    "apiLevel": "2.29"
}#都是字典类型


def run(protocol: protocol_api.ProtocolContext):

    # 1. Load labware
    tips_50 = protocol.load_labware("opentrons_flex_96_tiprack_50ul","B2")
    tips_200 = protocol.load_labware("opentrons_flex_96_tiprack_200ul","B3")
    

    #plate = protocol.load_labware("corning_96_wellplate_360ul_flat","D2")
    #Corning 板（360ul flat）：绝对不能放入Thermocycler模块。它没有全裙边，热循环模块的自动开盖/关盖机械结构无法抓取它；而且平底设计导致它无法与加热模块紧密贴合，升降温效率极差。
    plate = protocol.load_labware("opentrons_96_wellplate_200ul_pcr_full_skirt","D2")
    #所有的模块的耗材必须符合模块的要求，详情见各模块的Supported labware
    plate_buffer = protocol.load_labware("axygen_96_wellplate_500ul","D1")
    #设置一个plate，用来混匀mix

    # 3. Load trash
    chute = protocol.load_waste_chute()
    #The load_waste_chute() method takes no arguments, since D3 is the only valid location for the chute. However, there are multiple variant configurations of the waste chute, depending on how other methods in your protocol use it.
    
    # 4. Staging area slots
    #Slots A4 through D4 are the staging area slots. Pipettes can't reach the staging area, but these slots are always available in the API for loading and moving labware. 
    #Using a slot in column 4 as the location argument of load_labware() or the new_location argument of move_labware() will require the corresponding staging area slot in the robot's deck configuration:
    plate_1 = protocol.load_labware(load_name="corning_96_wellplate_360ul_flat", location="C3")  # no staging slots required
    plate_2 = protocol.load_labware(load_name="corning_96_wellplate_360ul_flat", location="B4")  # one staging slot required
    protocol.move_labware(labware=plate_1, new_location="A4")  # two staging slots required
    
    tips_200_1 = protocol.load_labware("opentrons_flex_96_tiprack_200ul","C4")
    tips_200_2 = protocol.load_labware("opentrons_flex_96_tiprack_200ul","D4")
    #然后这里C、D又需要两个staging slots
    '''你要读它的潜台词，就是说它只说能用load_labware()，意思就是别的都不行，什么load_module啊，load_trash啊，都不行，只有labware可以。
    1、硬件层（真机）：A4–D4 不是标配甲板，是可选拓展件 Staging Area Slot——把第 3 列对应槽的标准槽件拆掉、装上过桥件、向右延伸出第 4 列，最多装 4 个 23。装完必须在触摸屏或 Opentrons App 的 Deck Configuration 里登记，协议才能用 13——这才是“启用”的动作。
    2、API 层：登记后，load_labware 和 move_labware 随时可以指向第 4 列，但移液器的任何吸排/取头都会被拒——你遇到的就是这条 1。
    3、物理耦合：过桥件同时占据第 3 列原槽位，所以同排的第 3 列不能放带 caddy 的供电模块（C3 放模块 + C4 放板 = 冲突报错）13——普通耗材和吸头架不受影响。'''
    # 2. Load pipette
    right_pipette = protocol.load_instrument("flex_1channel_50","right",tip_racks=[tips_50]) 
    left_pipette = protocol.load_instrument("flex_8channel_1000","left",tip_racks=[tips_200,tips_200_1,tips_200_2])
    
    protocol.move_labware(tips_200_1, "C2",use_gripper=True)
    for _ in range(15):
        left_pipette.pick_up_tip()
        left_pipette.drop_tip()
        
        
        
        

    
  
    