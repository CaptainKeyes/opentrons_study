from opentrons import protocol_api

metadata = {
    "protocolName": "D17:Customizing Liquid Classes",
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
    tips_20 = protocol.load_labware(
        "opentrons_flex_96_tiprack_20ul","C1")
    # 2. Load 96-well plates
    plate = protocol.load_labware(
        "corning_96_wellplate_360ul_flat","D1")
    plate_384 = protocol.load_labware(
        "corning_384_wellplate_112ul_flat","D2") #这里混进来了一个384孔板
    # 3. Load 8-channel/96-channel pipettes：见Loading Pipettes页面
    pipette_50 = protocol.load_instrument(
        instrument_name="flex_1channel_50",mount="left",tip_racks=[tips_50])
    pipette_1000 = protocol.load_instrument(
        instrument_name="flex_1channel_1000",mount="right",tip_racks=[tips_200])
    # 4. Load trash
    trash = protocol.load_trash_bin("A3")
    
    # 5. Customizing Liquid Classes
    #You can create your own liquid class to customize transfer behavior for any liquid in a Flex protocol. To make changes, you can edit individual properties of an existing liquid class, or add properties to a new liquid class.
    # A. First add your pipettes, tips, trash, and labware. （同样的步骤）
    # B. Then, use get_liquid_class(): to specify the liquid class you'll make changes to:
    custom_water = protocol.get_liquid_class(name="water", version=1)
    custom_water_properties = custom_water.get_for(pipette_50, tips_50)
    #注意 get_for(pipette, tiprack) 这一步：液体类别的参数是按移液器和枪头组合分别定义的（P50 配 50 µL 枪头和 P1000 配 200 µL 枪头是两套参数），所以你改的是某一组合下的属性。所以这里只改了flex_50nel_50--opentrons_flex_96_tiprack_50ul这一组合的参数，如果要改flex_50nel_50--opentrons_flex_96_tiprack_20ul则需要单独设置
    # C. Next, edit individual liquid class properties based on your Flex pipette and tip combination.
    # 1. 下针（submerge）速度：edit aspirate submerge speed to 80 μL/sec
    custom_water_properties.aspirate.submerge.speed = 80
    #submerge 是吸液前针尖从孔口下插到液面下目标位置的动作。speed = 80 表示下插速度 80 µL/sec。下针太快会在液面处溅起液滴或产生气泡，黏稠液体尤其要慢。与之配套的还有 submerge.start_position（从哪个参考点开始下插）和 submerge.delay（下插前停顿）。
    
    # 2. 按体积分段的吸液流速（flow_rate_by_volume）：edit aspirate flow rate by volume for 10 μL and 20 μL volumes
    for (custom_water_aspirate_volume, custom_water_flow_rate) in [[10.0, 40.0], [20.0, 30.0]]:
        custom_water_properties.aspirate.flow_rate_by_volume.set_for_volume(custom_water_aspirate_volume, custom_water_flow_rate)
    #这是液体类别里最核心的概念：流速不是一个固定值，而是“体积→流速”的曲线。这里定义了两个锚点——吸 10 µL 时用 40 µL/sec，吸 20 µL 时用 30 µL/sec。小体积时流速必须慢（否则吸不满或精度差），大体积可以快。当实际吸液体积落在两个锚点之间（比如 15 µL），API 会线性插值自动算出流速。
    #set_for_volume(体积, 流速) 就是往这条曲线上设一个点。你贴的 for 循环写法（in [[10.0, 40.0], [20.0, 30.0]]）等价于遍历两组 (体积, 流速) 对，逐个设置。
    #详见Liquid Class Definitions：When your aspirate volume falls in between, like 100 µL, a linear interpolation automatically determines the flow rate.
    #同一次吸液内，流速恒定。 当你命令吸 100 µL，API 先查曲线得到一个流速值，然后整个 100 µL 的吸液动作从头到尾都用这个速度。不存在“前 10 µL 慢、后面逐渐加速”的动态变速——电机速度在一次 aspirate 指令内不变。
    #所以，针对乙醇等表面张力小的液体，不能用该规则，否则会导致倒吸进入移液器。  哈！然后你就发现opentrons针对volatile的官方参数中已经规定体积吸取速度了，确实比aqueous慢很多。人家还是比你要聪明多了。
   
    # 3. 回抽前延迟（retract delay）：edit to delay for 1 sec before retracting after an aspirate
    custom_water_properties.aspirate.retract.delay.enabled = True
    custom_water_properties.aspirate.retract.delay.duration = 1.0
    #retract 是吸完液后针尖抬离液面的动作。这两行让针尖在吸液结束后停 1 秒再抬针。用途：给液体一个“挂壁回流”的时间，减少针尖外侧挂的液滴被带到别处造成交叉污染或体积损失——吸黏稠液体、蛋白溶液时常用。
    
    # 4. 吸液针尖位置（aspirate_position）：edit aspirate tip position
    custom_water_properties.aspirate.aspirate_position = {
        "position_reference": "well-bottom",
        "offset": {"x": 1, "y": 2, "z": 3}
        }
    #定义吸液时针尖相对孔的位置：position_reference 是参考点（"well-top" 孔口平面 / "well-bottom" 孔底 / "liquid-meniscus" 液面），offset 是相对参考点的偏移量（单位 mm）。这里 z: 3 表示在孔口下方 3 mm 处吸液，x: 1, y: 2 还可以偏离孔中心——比如贴着孔壁吸（edge aspiration，减少挂壁液滴）。
    #这个有用，终于看到怎么调整枪头的点。打PCR的mix时就直接贴壁加就行
    
    # 5. 复用吸液位置作为排液位置：use aspirate tip position to set dispense tip position
    custom_water_properties.dispense.dispense_position = custom_water_properties.aspirate.aspirate_position
    #排液位置直接沿用上面定义的吸液位置，不用重复写一遍。
    
    # D. Then, complete your transfers with the modified custom_water liquid class.
    pipette_50.transfer_with_liquid_class(
        liquid_class=custom_water,
        volume=15,
        source=plate["A1"],
        dest=plate_384["B1"],
    )
    
    #github原文中写："airGapByVolume": [[1.0, 0.1],[49.9, 0.1],[50.0, 0.0]]。所以就是0.1ul的空气间隙
    #All Opentrons-verified liquid classes position the pipette relative to the well. To customize your liquid class to use meniscus-relative locations, set the positionReference to "liquid-meniscus" for actions like an aspirate or dispense.
    #就是说如果要设定liquid-meniscus的话（aspirate_position或者dispense_position，就得另外定义。

    
    # 6. Customizing Liquid Classes (PCR master mix)
    custom_pcrmix_liquid_class=protocol.create_and_start_step_group(
        name = "custom_pcrmix_liquid_class",description = "custom_pcrmix adapt from water_v2")
    #a.先选择一个要改的liquid
    custom_pcrmix = protocol.get_liquid_class(name="water", version=2)
    #ValueError [line 85]: Liquid class definition not found for 'water' version 4. 所以就能看出，version其实就是github中opentrons/shared-data/liquid-class/definitions/1/中的三中liquid class。里面有1,2,3，说明现在一共是3个版本
    custom_pcrmix_properties = custom_pcrmix.get_for(pipette_50, tips_50)
    #Flex pipette中，就没有20ul的tips这个东西，那你问为啥还能看到20ul枪头盒，那是人家OT-2的，关你flex什么事
    '''
    不需要背，因为整个 aspirate 配置只有 6 组，每组管一个动作阶段。按机器人实际执行顺序排：
    aspirate（吸液阶段）
    ├── submerge          下针：start_position（从哪开始）、speed（下插速度）、delay
    ├── aspirate_position 吸液时针尖在哪：position_reference + offset
    ├── flow_rate_by_volume  流速曲线：[(体积, 流速), ...]，中间体积线性插值
    ├── correction_by_volume 体积校正曲线：[(体积, 校正量), ...]（补偿系统误差）
    ├── delay             吸完液后停顿：enabled + duration
    ├── pre_wet           预润湿：True/False（就一个开关，无子参数）
    ├── mix               吸前混匀：enabled + repetitions + volume
    └── retract           抬针：end_position、speed、air_gap_by_volume（空气间隔）、
                            delay（抬针前停顿）、touch_tip（蹭壁）
    
    dispense（排液阶段）结构几乎对称，多两个：
    ├── push_out_by_volume  打完挤出的额外体积（把挂壁那滴挤出去）
    └── blowout             吹洗：enabled + location + flowRate
    记忆方法：每个阶段 = 下针 → 吸 → 抬，三个动作各配“位置、速度、停顿”三件套。dispense 同理。
    '''
    
    '''
    #Submerge
    #position
    --------7. submerge.start_position 设到了孔口以下--------
    well-top + z:-3 = 孔口下方 3 mm。start_position 的设计意图是液面上方的悬停点，针从这里以 submerge.speed 慢速入液。执行器会检查该点是否在液面内，在液面内直接报错
github.com。你的场景（~165 µL Mix 在 500 µL 孔里）可能侥幸在液面之上，但换一块装得满的板就崩。而且起点若已在孔内，针会以 90 mm/s 穿过空气直接刺入液面，慢速入液就白设了。建议用液面参考，装多满都安全：
    custom_pcrmix_properties.aspirate.submerge.start_position = {
    "position_reference": "well-top",
    "offset": {"x": 0, "y": 0, "z": -3}
    }
    
    #speed
    --------9. 对黏稠液体，两个速度偏快--------
    PCR 2×Mix 含甘油偏黏稠，官方 viscous 类的参考值：submerge.speed = 4、retract.speed = 4 mm/sec。你的 90 和 50 接近水类配置。可以在 4–50 之间折中，但这是需要用真机或称重验证的项，模拟器只能验证流程不验证体积。
    custom_pcrmix_properties.aspirate.submerge.speed = 90
    
    #delay
    --------2. 第1处 delay 直接赋数值--------
    delay 是对象 {enabled, duration}，赋一个数会报类型错误。正确写法是两行都要
    不需要 delay 的地方（如 submerge），写 enabled = False 或干脆不碰，不要赋 0。
    custom_pcrmix_properties.aspirate.submerge.delay = 0

    #aspirate_position
    custom_pcrmix_properties.aspirate.aspirate_position = {
    "position_reference": "liquid-meniscus",
    "offset": {"x": 0, "y": 0, "z": -2}
    }
    #flow_rate_by_volume
    --------8. 流速曲线方向反了--------
    你设的是 5 µL→50、20 µL→40、100 µL→30 µL/sec，随体积递减。官方 verified class 全部相反：小体积慢（精度）、大体积快（效率），如 viscous 类 1 µL→7、10 µL→10、50 µL→50
docs.opentrons.com。官方文档示例里 [[10,40],[20,30]] 只是演示语法的填充值，不是推荐工艺。按你 D10 加 8.5 µL Mix 的场景，50 µL 枪头的合理锚点比如 [[5, 15], [20, 30], [50, 50]]。另外 100 µL 锚点超出 50 µL 枪头量程，是无效锚点。
    for (custom_pcrmix_aspirate_volume, custom_pcrmix_flow_rate) in [[5.0, 50.0], [20.0, 40.0], [100.0, 30.0]]:
    custom_pcrmix_properties.aspirate.flow_rate_by_volume.set_for_volume(custom_pcrmix_aspirate_volume, custom_pcrmix_flow_rate)
    
    #不是“拟合一条平滑曲线”，而是分段线性插值（piecewise linear）：把三个锚点按体积排序后，相邻两点之间直接连直线段。
    #注意：1）超出定义范围会“截断”而不是外推；2）每次移液指令只查一次表
    #correction_by_volume
    --------5. correction_by_volume = 0.0--------
    它和 flow_rate_by_volume 一样是曲线对象，赋标量会报错。想表达“不校正”，什么都不用写——默认值 [(0.0, 0.0)] 就是零校正；要显式设置就用 set_for_volume(0.0, 0.0)。
    custom_pcrmix_properties.aspirate.correction_by_volume = 0.0
    
    #delay
    --------3. 第2处 delay 直接赋数值--------
    注意你把 aspirate.delay.enabled = True 那行注释掉了——正确写法是两行都要
    #custom_pcrmix_properties.aspirate.delay.enabled = True
    custom_pcrmix_properties.aspirate.delay = 0.8
    
    #pre_wet
    custom_pcrmix_properties.aspirate.pre_wet = True
    #用和正式吸液相同的体积（比如你要转 8.5 µL，就用 8.5 µL 预润湿）
    #复用你设置的 aspirate/dispense 流速和延迟参数。所以这里delay的步骤也会被算进去
    #不做 push out（最后不挤一滴）
    #consolidate（汇液）操作会自动忽略 pre_wet 
    #mix
    --------6. mix 先开开关、再整体赋值，开关被覆盖--------
    第二行把 mix 对象整个换掉，新字典里没有 enabled，回落到默认值 False——混匀被静默跳过，模拟器不会报任何警告。教训：编辑已有 liquid class 时逐字段赋值，不要整体赋字典（position 类字段除外，官方文档明确支持字典赋值）
    还没学会走路呢，就想学跑，先逐字段赋值，先摸清楚有哪些参数再说吧
    custom_pcrmix_properties.aspirate.mix.enabled = True
    custom_pcrmix_properties.aspirate.mix = {
    "repetitions": 3,
    "volume" : 30
    }
    
    #retract
    custom_pcrmix_properties.aspirate.retract.end_position = {
    "position_reference": "well-top",
    "offset": {"x": 0, "y": 0, "z": 2}
    }
    --------9. 对黏稠液体，两个速度偏快-------
    custom_pcrmix_properties.aspirate.retract.speed = 50
    for (custom_pcrmix_aspirate_retract_volume, custom_pcrmix_aspirate_airgap_volume) in [[5.0, 2], [10.0, 4], [50.0,6]]:
    custom_pcrmix_properties.aspirate.retract.air_gap_by_volume.set_for_volume(custom_pcrmix_aspirate_retract_volume, custom_pcrmix_aspirate_airgap_volume)
    
    --------4. 第3处 delay 直接赋数值--------
    custom_pcrmix_properties.aspirate.retract.delay = 1
    
    --------1. touch_tip 整段：字典语法错误 + 键名错误--------
    字典里不能用 =，这是 SyntaxError，整个脚本无法解析
    即使改成 : 也不对——你把独立 API pipette.touch_tip(location, radius, v_offset, speed) 的参数搬过来了，但 liquid class 里的 touch_tip 只有 4 个字段：enabled、z_offset、speed、mm_from_edge（源码里 radius 被固定为 1，位置固定用 retract 的 end_position）多出的键会触发验证错误。
    --------10. touch_tip 的参数语义映射--------
    独立 API 的 radius=0.36（距孔心 36% 半径）→ liquid class 用 mm_from_edge（距孔壁的绝对 mm）。换算：Ø6.5 mm 孔半径 3.25 mm，等效 mm_from_edge ≈ 3.25×(1−0.36) ≈ 2.1。但去液滴本来就该贴近壁，直接用 0.5 更合理。
    独立 API 的 v_offset 相对孔顶；liquid class 的 z_offset 相对 end_position。你的 end_position 是孔顶 +2，要实现“孔顶下 2.2 mm 蹭壁”“，z_offset 应为 −4.2，不是 −2.2（−2.2 会让针尖只入孔 0.2 mm，几乎蹭不到壁）
    custom_pcrmix_properties.aspirate.retract.touch_tip = {
    location = None, 
    radius=0.36, 
    v_offset= -2.2, 
    speed=70.2}
    '''
    # ===== Aspirate =====
    #修改后的完整代码
    # ===== Submerge =====
    custom_pcrmix_properties.aspirate.submerge.start_position = {
        "position_reference": "liquid-meniscus",
        "offset": {"x": 0, "y": 0, "z": 2}          # 液面上方 2 mm 起插
    }
    custom_pcrmix_properties.aspirate.submerge.speed = 90
    # submerge.delay 不需要就不碰（默认关闭）
    
    # ===== 吸液位置 =====
    custom_pcrmix_properties.aspirate.aspirate_position = {
        "position_reference": "liquid-meniscus",
        "offset": {"x": 0, "y": 0, "z": -2}
    }
    
    # ===== 流速曲线：小体积慢、大体积快 =====
    for vol, fr in [[5.0, 15.0], [20.0, 30.0], [50.0, 50.0]]:
        custom_pcrmix_properties.aspirate.flow_rate_by_volume.set_for_volume(vol, fr)
    
    # ===== correction_by_volume：不校正就不写 =====
    
    # ===== 吸后停顿 =====
    custom_pcrmix_properties.aspirate.delay.enabled = True
    custom_pcrmix_properties.aspirate.delay.duration = 0.8
    
    # ===== 混匀：逐字段赋值 =====
    custom_pcrmix_properties.aspirate.mix.enabled = True
    custom_pcrmix_properties.aspirate.mix.repetitions = 1 #在配mix时候就应该已经混匀了，所以在加样是就不需要混
    custom_pcrmix_properties.aspirate.mix.volume = 30
    
    # ===== 预润湿（纯布尔，唯一可以直接赋值的）=====
    custom_pcrmix_properties.aspirate.pre_wet = True
    #不是，这里预润洗不就相当于混匀吗，其实可以直接并在混匀操作中
    
    # ===== Retract：包括air_gap =====
    custom_pcrmix_properties.aspirate.retract.end_position = {
        "position_reference": "well-top",
        "offset": {"x": 0, "y": 0, "z": 1.5}
    }
    custom_pcrmix_properties.aspirate.retract.speed = 50
    custom_pcrmix_properties.aspirate.retract.delay.enabled = True
    custom_pcrmix_properties.aspirate.retract.delay.duration = 1.0
    for tip_vol, airgap in [[5.0, 2.0], [10.0, 4.0], [50.0, 6.0]]:
        custom_pcrmix_properties.aspirate.retract.air_gap_by_volume.set_for_volume(tip_vol, airgap)
    '''air_gap 在 liquid class schema 里没有自己的位置参数——但也不是简单地"固定在 end_position"。
    retract_after_aspiration 的完整顺序是：移动到 end_position → retract.delay → touch_tip（结束后回到 end_position）→ 吸空气间隔。吸空气前有一个判断：
    # 如果 retract 位置低于"安全位置"（孔顶+2mm），先抬到安全位置再吸空气
    if retract_location.point.z < well.get_top(AIR_GAP_LOC_Z_OFFSET_FROM_WELL_TOP).z:
        move_to(孔顶 + 2mm)        # 保持 x/y 不变，只抬 z
    self._add_air_gap(...)          # air_gap_in_place：在当前位置原地吸入
    所以规则是：
    你的 end_position	空气间隔在哪里吸
    z ≥ 孔顶+2 mm	就在 end_position 原地吸，没有额外移动
    z < 孔顶+2 mm（你的情况：z=1.5）	先自动抬到孔顶+2 mm，再吸
    
    空气间隔的作用是"在针口和液体之间垫一段空气封条防滴漏"。吸这段空气时针尖必须明确离开液面——针尖若还贴着液面，吸进去的就是液体而不是空气，间隔体积就不准。孔顶+2 mm 是保证针尖完全离开孔内液体区的保险高度。因为唯一合理的位置就是"抬针终点、且足够高"，所以官方没给它单独的位置参数：想控制空气间隔的位置，就改 retract.end_position。如果你把 end_position 设为 z ≥ 2，那次额外的抬升移动就消失了（省一步动作）。

    排液侧（dispense.retract）的空气间隔用的是同一条规则、同一个 2 mm 常量。'''
    
    # ===== touch_tip：liquid class 版 4 个字段 =====
    custom_pcrmix_properties.aspirate.retract.touch_tip.enabled = True
    custom_pcrmix_properties.aspirate.retract.touch_tip.z_offset = -4.2   # 相对 end_position(+1.5)，即孔顶下 2.7 mm
    custom_pcrmix_properties.aspirate.retract.touch_tip.speed = 30
    custom_pcrmix_properties.aspirate.retract.touch_tip.mm_from_edge = 0.7
    ## 一个记忆规律
    #这套属性对象里，**只有 `pre_wet` 是纯布尔、只有 position 类字段支持字典赋值**；其余子对象（delay、mix、touch_tip、blowout）都是 `enabled` + 各自参数，必须逐字段设置。写完用 `opentrons_simulate` 跑一遍，再打印 `custom_pcrmix_properties.aspirate` 检查每个字段的实际值——能立刻发现 mix 那种静默失效。
    
    # ===== Dispense =====
    # ===== Submerge =====
    custom_pcrmix_properties.dispense.submerge.start_position = {
        "position_reference": "well-top",
        "offset": {"x": -3, "y": 0, "z": 2}          # 孔上方 2 mm 起插
    }#你要是这么说，好像也不能单纯定liquid_class。因为我加样孔不一定是384还是96
    '''三种解法（按推荐排序）：

    offset 全部归零（x0 y0），只用 z 偏移——最稳，跨 96/384 都安全，贴壁需求交给 touch_tip（它的 mm_from_edge 是按当前孔的壁自动算的，天然跨板通用）
    按板几何各建一个液体类别：define_liquid_class(name="pcrmix_96", base_liquid_class=...) 和 pcrmix_384，共享工艺参数、只差位置 offset
    offset 收敛到最小孔半宽以内（|x|,|y| ≤ 1.8 mm）——一个 class 通吃，但贴壁效果打折扣

你的 D17 实验如果固定用 384 板，选方案 2 最干净；如果两种板都要跑，方案 1。'''
    custom_pcrmix_properties.dispense.submerge.speed = 90
    # submerge.delay 不需要就不碰（默认关闭）
    
    # ===== 打液位置 =====
    custom_pcrmix_properties.dispense.dispense_position = {
        "position_reference": "well-top",
        "offset": {"x": -3, "y": 0, "z": -2}
    }
    
    # ===== 流速曲线：小体积慢、大体积快 =====
    for vol, fr in [[5.0, 30.0], [50.0, 50.0]]:
        custom_pcrmix_properties.dispense.flow_rate_by_volume.set_for_volume(vol, fr) #对于PCR mix，推的慢一点一般就不会有补偿液体的问题
    
    # ===== correction_by_volume：不校正就不写 =====
    
    # ===== push_out_by_volume：枪头第二档 =====
    for vol, pu_v in [[2.0, 2], [20.0, 1.5], [50, 1.0]]:
        custom_pcrmix_properties.dispense.push_out_by_volume.set_for_volume(vol, pu_v)
    #push_out 不是独立命令。源码里它是主排液调用的一部分——dispense(volume, ..., push_out=额外体积)，活塞在排完 40 µL 后多走一段行程把多出的体积挤出去。它发生在排液位置、用排液流速，和主排液合并成同一条日志（“排液40µL”那一步的末尾）。所以你在日志里找不到单独的 push_out 步骤——这是正常的。
    
    # ===== 打后停顿 =====
    custom_pcrmix_properties.dispense.delay.enabled = True
    custom_pcrmix_properties.dispense.delay.duration = 0.6
    
    # ===== 混匀：逐字段赋值 =====
    custom_pcrmix_properties.dispense.mix.enabled = False #悬空加样，混匀就浪费枪头了
    
    # ===== Retract =====
    custom_pcrmix_properties.dispense.retract.end_position = {
        "position_reference": "well-top",
        "offset": {"x": -2, "y": 1, "z": 0}
    }
    custom_pcrmix_properties.dispense.retract.speed = 50
    #air_gap就没必要了吧——不写不等于关闭。你的基类是 water，50 µL 枪头的默认曲线自带 0.1 µL 空气间隔。想真关掉要显式归零。
    custom_pcrmix_properties.dispense.retract.delay.enabled = True
    custom_pcrmix_properties.dispense.retract.delay.duration = 0.5
    
    custom_pcrmix_properties.dispense.retract.blowout.enabled = True
    custom_pcrmix_properties.dispense.retract.blowout.blowout_position = {
        "position_reference": "well-top",
        "offset": {"x": -2.5, "y": 1.5, "z": -1}
        }
    custom_pcrmix_properties.dispense.retract.blowout.flow_rate = 60
    #设了 blowout_position 后，in_place=False，移动动作在 blow_out 命令内部完成，不会生成单独的“正在移动到…”步骤行。所以设不设这个参数，步骤日志的结构完全一样——都是“暂停0.5s → 排空 → 触碰孔壁 → 移回”。日志没法用来判断，看桌面视图动画：播放到“排空”那一步时，针尖应该从 end_position (x-2, y1) 挪到 (x-2.5, y1.5, z-1)。
    
    # ===== touch_tip：liquid class 版 4 个字段 =====
    custom_pcrmix_properties.dispense.retract.touch_tip.enabled = True
    custom_pcrmix_properties.dispense.retract.touch_tip.z_offset = -2.2   # 相对 end_position(0)，即孔顶下 2.2 mm
    custom_pcrmix_properties.dispense.retract.touch_tip.speed = 30
    custom_pcrmix_properties.dispense.retract.touch_tip.mm_from_edge = 0.7
    #touch_tip后，枪头回到retract.end_position的位置
    #之后如果还有空气间隔，针会再抬到孔顶+2 mm 的安全高度吸空气（上一轮讲过的硬编码规则）；new_tip="always" 时接着去弃头。
    #如前文所说，air_gap并不是不设置就不执行，而是默认执行，除非显式关闭，如在不同体积均设置air_gap_volumn=0
    
    #模拟器中：“准备使用 Flex 1-Channel 50 µL 吸液" = prepare_to_aspirate()：活塞复位到可吸液位置。它出现在这里是因为 blowout 后活塞留在下位（ready_to_aspirate = False），下次吸液前必须复位
    #模拟器中：“配置…以吸液50µL" = configure_for_volume(50)：Flex 50 µL 移液器有高/低体积两种驱动模式，引擎按下一次转移的体积（50 µL）选模式
    
    protocol.comment(f"{custom_pcrmix_properties.aspirate}")
    protocol.comment(f"{custom_pcrmix_properties.dispense}")
    pipette_50.pick_up_tip()
    pipette_50.measure_liquid_height(plate["A2"])
    pipette_50.transfer_with_liquid_class(
        liquid_class=custom_pcrmix,
        volume=40,
        source=plate["A2"],
        dest=plate_384["B2"],
        new_tip="never"
    )
    pipette_50.drop_tip()
    custom_pcrmix_liquid_class.end_group()
 
   
    
    
        
        
    
    
    
    
    