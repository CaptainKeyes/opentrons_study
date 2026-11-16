from opentrons import protocol_api

metadata = {
    "protocolName": "D16:Liquid Class认识与已有的三种Class的使用",
    "author": "Your Name"
}#都是字典类型

requirements = {
    "robotType": "Flex",
    "apiLevel": "2.29"
}#都是字典类型


def run(protocol: protocol_api.ProtocolContext):
    

    # 1. Load a tiprack for 50/200 µL tips
    tips_50 = protocol.load_labware(
        "opentrons_flex_96_tiprack_50ul","C2")
    tips_200 = protocol.load_labware(
        "opentrons_flex_96_tiprack_200ul","C3")
    # 2. Load 96-well plates
    plate = protocol.load_labware(
        "corning_96_wellplate_360ul_flat","D1")
    plate_384 = protocol.load_labware(
        "corning_384_wellplate_112ul_flat","D2") #这里混进来了一个384孔板
    # 3. Load 8-channel/96-channel pipettes：见Loading Pipettes页面
    pipette_1chan = protocol.load_instrument(
        instrument_name="flex_1channel_50",mount="left",tip_racks=[tips_50])
    pipette_8chan = protocol.load_instrument(
        instrument_name="flex_8channel_50",mount="right",tip_racks=[tips_200])
    # 4. Load trash
    trash = protocol.load_trash_bin("A3")
    
    # 5. Liquid Class Properties
    #Opentrons-verified liquid classes are based on the properties of common liquids: water, ethanol, and glycerol.
    '''
    Opentrons-verified liquid class 	Description 	Load name
    Aqueous 	Based on deionized water 	water
    Volatile 	Based on 80% ethanol 	ethanol_80
    Viscous 	Based on 50% glycerol 	glycerol_50
    '''
    #Each Opentrons-verified liquid class is defined by a set of these properties. 一共13个特性，设置liquid class的时候要注意。
    '''
    Submerge position: The pipette begins at this position above the liquid.
    Submerge speed: The pipette submerges into the liquid at this speed.
    Delay after submerging: The pipette delays a specified amount of time:
        before submerging into or retracting from liquid.
        before or after an aspirate or dispense.
        after a push out.
    Mix liquid: The pipette mixes liquid inside the well before an aspirate or after a dispense.
    Pre-wet tip: The pipette pre-wets the attached tip before aspirating liquid.
    Aspirate flow rate
    Dispense flow rate
    Retract position: The pipette retracts from the liquid and moves to this position. 嗯？枪头可以移动XY坐标碰壁了？
    Retract speed: The pipette retracts from the liquid at the specified speed.
    Push out
    Touch tip
    Air gap
    Blow out
    A liquid class definition specifies values for each property. When your Flex protocol includes a liquid class, these property values automatically define transfer behavior. For example, if you use the transfer_with_liquid_class() command to transfer a viscous liquid, the pipette submerges into the liquid and aspirates more slowly to prevent air bubbles from forming.
    '''
    # 6. Using Liquid Classes
    #This section covers selecting a liquid class and using the transfer_with_liquid_class() method. For more details, including using the distribute_with_liquid_class() and consolidate_with_liquid_class() methods.
    # A. Start by defining the tips, trash, pipette, and labware used in your transfers. （显然已完成）
    # B. ProtocolContext.get_liquid_class(): select an Opentrons-verified liquid class and save its results to a variable. get_liquid_class() takes into account the pipette and tip racks in your protocol and only loads the relevant portion of the liquid class definition. 
    #relevant portion：相关的部分（指 API 不会加载整个庞大的定义文件，只提取当前硬件配置所需的部分）。
    # select liquid class to use in your protocol
    viscous_liquid = protocol.get_liquid_class(name="glycerol_50")
    aqueous_liquid = protocol.get_liquid_class(name="water")
    volatile_liquid = protocol.get_liquid_class(name="ethanol_80")
    # C. InstrumentContext.transfer_with_liquid_class(): transfer an aqueous, volatile, or viscous liquid defined in a Flex protocol. This method requires the stored set of properties defined earlier, viscous_liquid, instead of the glycerol_50 load name. It accepts additional arguments that let you specify your liquid, volume, source and destination wells, tip handling preferences, and trash location.
    #In the example below, a Flex 1-channel pipette will transfer 50 µL of your viscous_liquid from well A1 of the plate to well A1-A10 of the destination plate. A new tip is used for each well transfer, and each tip is dropped in the trash bin loaded in slot A3.
    # transfer with the viscous liquid class
    pipette_1chan.transfer_with_liquid_class(
        liquid_class=viscous_liquid,
        volume=50,
        source=plate["A1"],
        dest=plate_384["A1"],
        new_tip="always",
        trash_location=trash
        )
    # Sources and destinations should beof the same Length in order to perform a transfer. To transfer Liquid from one source to many destinations, use 'distribute_liquid', to transfer Liquid to one destinationfrom many sources, use 'consolidate_liquid'.
    #唉？这里怎么弄，那就只能用循环一个个写？不过也是，transfer本来也就是一个个写
    '''Here, the glycerol_50 viscous liquid class definition accounts for all other transfer behavior, like flow rate, whether or not to add an air gap or delay, and submerge and retract speeds. 
    For each aspirate, the pipette:
    Moves to 2 mm above the top of the source well at 4 mm/sec.
    Submerges to 2 mm above the bottom of the source well at 4mm/sec.
    Aspirates 50 µL at 50 µL/sec with a volume correction.
    Delays for 1 second.
    Retracts to 2 mm above the top of the well at 4 mm/sec.

    And for each dispense, the pipette:
    Moves to 2 mm above the top of the destination well at 4 mm/sec.
    Submerges to 2 mm above the top of the destination well at 4 mm/sec.
    Dispenses 50 µL at 25 µL/sec with a volume correction.
    Pushes out a volume of air equivalent to 3.9 µL
    Delays for 0.5 second.
    Retracts to 2 mm above the top of the well at 4 mm/sec.
    '''
    # transfer with the viscous liquid class

    pipette_1chan.transfer_with_liquid_class(
        liquid_class=aqueous_liquid,
        volume=50,
        source=plate["B1"],
        dest=plate_384["B1"],
        new_tip="once",
        trash_location=trash
        )
    pipette_1chan.pick_up_tip()
    pipette_1chan.transfer_with_liquid_class(
        liquid_class=volatile_liquid,
        volume=50,
        source=plate["C1"],
        dest=plate_384["C1"],
        new_tip="never",
        trash_location=trash
        )
    pipette_1chan.drop_tip()

    
    
    
    
    
    
    
    