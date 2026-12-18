from opentrons import protocol_api

metadata = {
    "protocolName": "D22:Parameters实用案例：Dry Run",
    "author": "Your Name"
}#都是字典类型

requirements = {
    "robotType": "Flex",
    "apiLevel": "2.29"
}#都是字典类型

'''
When testing out a new protocol, it's common to perform a dry run to watch your robot go through all the steps without actually handling samples or reagents. This use case explores how to add a single Boolean parameter for whether you're performing a dry run.

The code examples will show how this single value can control:
    Skipping module actions and long delays.
    Reducing mix repetitions to save time.
    Returning tips (that never touched any liquid) to their racks.
    
To keep things as simple as possible, this use case only focuses on setting up and using the value of the dry run parameter, which could be just one of many parameters in a complete protocol.
发现了没，这三个功能都是NEB protocol中都用到过的东西
'''

def add_parameters(parameters: protocol_api.ParameterContext):
    #First, we need to set up the dry run parameter. We want to set up a simple yes/no choice for the technician running the protocol, so we’ll use a Boolean parameter:
    parameters.add_bool(
        variable_name="dry_run",
        display_name="Dry Run",
        description=(
            "Skip delays,"
            "shorten mix steps,"
            "and return tips to their racks."
        ),
        default=False
    )
    #This parameter is set to False by default, assuming that most runs will be live runs. In other words, during run setup the technician will have to change the parameter setting to perform a dry run. If they leave it as is, the robot will perform a live run.
    #一般说呢，Dry Run的意思就是干跑，也就是没有样品，先全流程跑一遍，默认是False呢，就是默认要上样品实际跑。
    #Additionally, since "dry run" can have different meanings in different contexts, it's important to include a description that indicates exactly what the parameter will control — in this case, three things. The following sections show how to accomplish each of those when the dry run parameter is set to True.
    #为了技术员的眼睛和脑子，还是把description写的较为完备一点
    
def run(protocol: protocol_api.ProtocolContext):
    tips_50 = [
        protocol.load_labware("opentrons_flex_96_tiprack_50ul",w)
        for w in ["B2","B3","C2"]
        ]   
    tips_200 = protocol.load_labware("opentrons_flex_96_tiprack_200ul","C1")
    plate = protocol.load_labware("corning_96_wellplate_360ul_flat","D1")
    plate_1 = protocol.load_labware("corning_96_wellplate_360ul_flat","D2") 
    
    pipette = protocol.load_instrument("flex_8channel_50","right",tips_50)
    chute = protocol.load_waste_chute()
    tc_mod = protocol.load_module("thermocyclerModuleV2")
    tc_mod.open_lid()
    #thermocycler不需要adapter，且每次加载都要必须开盖
    
    #1. Skipping delays
    #Many protocols have built-in delays, either for a module to work or to let a reaction happen passively. Lengthy delays just get in the way when verifying a protocol with a dry run. So wherever the protocol calls for a delay, check the value of protocol.params.dry_run and make the protocol behave accordingly.
    #本来就是明天要学的内容
    #For example, consider a simple delay() command. Wrap it in an if statement so the delay only executes when the run is not a dry run: 
    if protocol.params.dry_run is False:
        protocol.delay(minutes=5)
    #You can extend this approach to more complex situations, like module interactions. For example, in a protocol that moves a plate to the Thermocycler for an incubation, you'll want to perform all the movement steps — opening and closing the module lid, and moving the plate to and from the block — but skip the heating and cooling time. The simplest way to do this is, like in the delay example above, to wrap each skippable command: 
    #目的是保留所有动作，只是不跑程序而已
    protocol.move_labware(labware=plate, new_location=tc_mod, use_gripper=True)
    if protocol.params.dry_run is False:
        tc_mod.set_block_temperature(4)
        tc_mod.set_lid_temperature(100)
    tc_mod.close_lid()
    pcr_profile = [
        {"temperature": 68, "hold_time_seconds": 180},
        {"temperature": 98, "hold_time_seconds": 180},
    ]
    if protocol.params.dry_run is False:
        tc_mod.execute_profile(
            steps=pcr_profile, repetitions=1, block_max_volume=50
        )
    tc_mod.open_lid()
    protocol.move_labware(labware=plate, new_location="C3", use_gripper=True)
    
    #能看到这里面默认的就只有move_labware,close_lid,open_lid，如果dry_run is False的话，再去跑set_tempreature/pcr_profile等程序
    
    #2. Shortening mix steps
    #Similar to delays, mix steps can take a long time because they are inherently repetitive actions. Mixing ten times takes ten times as long as mixing once! To save time, set a mix repetitions variable based on the value of protocol.params.dry_run and pass that to mix():
    #这是原来的NEB脚本中没写的东西，就是可以减少mix的数量。NEB protocol中大量的mix，看的脑袋疼，实际上，dry_run让pipette重悬1次，确保步骤没错就行
    if protocol.params.dry_run is True:
        mix_reps = 1
    else:
        mix_reps = 10
        
    pipette.pick_up_tip()
    pipette.mix(repetitions=mix_reps, volume=50, location=plate["A1"].bottom())
    
    #Note that this checks whether the dry run parameter is True. If you prefer to set up all your if statements to check whether it's False, you can reverse the logic:
    if protocol.params.dry_run is False:
        mix_reps = 10
    else:
        mix_reps = 1
    #这一段是废话，学了和没学没差别
    
    #3. Returning tips
    #Tips used in a dry run should be reusable — for another dry run, if nothing else. It doesn't make sense to dispose of them in a trash container, unless you specifically need to test movement to the trash. You can choose whether to use drop_tip() or return_tip() based on the value of protocol.params.dry_run. If the protocol doesn't have too many tip drop actions, you can use an if statement each time:
    #浪费枪头是个坏习惯
    if protocol.params.dry_run is True:
        pipette.return_tip()
    else:
        pipette.drop_tip()
    #However, repeating this block every time you handle tips could significantly clutter your code. Instead, you could define it as a function:
    def return_or_drop(pipette):
        if protocol.params.dry_run is True:
            pipette.return_tip()
        else:
            pipette.drop_tip()
    #这就是NEB protocol的解法，定义一个return_tip函数
    #Then call that function throughout your protocol:
    pipette.pick_up_tip()
    return_or_drop(pipette)
    #Additionally, if your protocol uses enough tips that you have to replenish tip racks, you'll need separate behavior for dry runs and live runs. In a live run, once you've used all the tips, the rack is empty, because the tips are in the trash. In a dry run, once you've used all the tips in a rack, the rack is full, because you returned the tips.
    #The API has methods to handle both of these situations. To continue using the same tip rack without physically replacing it, call reset_tipracks(). In the live run, move the empty tip rack off the deck and move a full one into place:
    if protocol.params.dry_run is True:
        pipette.reset_tipracks()
    #复位pipette，引起前面的tip都没用过。
    #比较pipette.reset_tipracks()（pipette级别的调动，内部会调用tiprack.reset()函数）和tiprack.reset()（tiprack级别的调动，只是把该tiprack中的tip复位）
    else:
        protocol.move_labware(
            labware=tips_50[0], new_location=chute, use_gripper=True
        )
        protocol.move_labware(
            labware=tips_50[1], new_location="B2", use_gripper=True
        )
        discarded = tips_50.pop(0)    
        # 返回被扔掉的架，后面有可能会用到。不过大概率是用不到的，直接tips_50 = tips_50[1:]，然后再赋值给pipette.tip_racks就行。
        pipette.tip_racks = tips_50
    '''2. 官方文档明确给出了“加载后修改枪头架”的正确入口
    Loading Pipettes 页 staging.docs.opentrons.com：
    "You can also edit a pipette's tip racks after loading it by setting its InstrumentContext.tip_racks property."
    官方认可的后加载修改方式就是属性赋值，不是去改外面的列表。而且文档还提醒 staging.docs.opentrons.com：某些方法（如 configure_nozzle_layout()）会重置 tip_racks——如果哪天 API 内部改成拷贝列表，del 写法会静默失效，老错误复发且没有任何报错提示。'''
    #You can modify this code for similar cases. You may be moving tip racks by hand, rather than with the gripper. Or you could even mix the two, moving the used (but full) rack off-deck by hand — instead of dropping it down the chute, spilling all the tips — and have the gripper move a new rack into place. Ultimately, it's up to you to fine-tune your dry run behavior, and communicate it to your protocol's users with your parameter descriptions.
    
    #所以连起来可以写个小程序
    #跳过步骤
    def pcr_dry_run(plate,newloc):   
        protocol.move_labware(labware=plate, new_location=tc_mod, use_gripper=True)
        if protocol.params.dry_run is False:
            tc_mod.set_block_temperature(4)
            tc_mod.set_lid_temperature(100)
        tc_mod.close_lid()
        pcr_profile = [
            {"temperature": 68, "hold_time_seconds": 180},
            {"temperature": 98, "hold_time_seconds": 180},
        ]
        if protocol.params.dry_run is False:
            tc_mod.execute_profile(
                steps=pcr_profile, repetitions=1, block_max_volume=50
            )
        tc_mod.open_lid()
        protocol.move_labware(labware=plate, new_location=newloc, use_gripper=True)
    #减少混匀
    def short_mix(well):
        if pipette.has_tip:return_or_drop(pipette)
        if protocol.params.dry_run is True:
            mix_reps = 1
        else:
            mix_reps = 10
        pipette.pick_up_tip()
        pipette.mix(repetitions=mix_reps, volume=50, location=well.bottom())
        return_or_drop(pipette) #这个函数之前写过了
    
    pcr_dry_run(plate_1,"A3")
    short_mix(plate_1["E3"])
    
    
    