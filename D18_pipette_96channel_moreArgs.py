from opentrons import protocol_api

from opentrons.protocol_api import COLUMN, ALL, PARTIAL_COLUMN, ROW,SINGLE

metadata = {
    "protocolName": "D18:Partial Tip Pickup 96 channel",
    "author": "Your Name"
}#都是字典类型

requirements = {
    "robotType": "Flex",
    "apiLevel": "2.29"
}#都是字典类型


def run(protocol: protocol_api.ProtocolContext):
    '''
    By default, multi-channel pipettes always use all of their nozzles to pick up tips and handle liquids: an 8-channel pipette picks up 8 tips at once, and a 96-channel pipette picks up 96 tips at once. Partial tip pickup lets you configure a multi-channel pipette to use fewer tips. This expands the liquid handling capabilities of your robot without having to physically switch pipettes, and is especially useful for the Flex 96-Channel Pipette, which occupies both pipette mounts.
    Before getting started with partial tip pickup, make sure your protocol specifies an API version that supports the configuration you need.
    Pipette 	Partial configuration 	Minimum API version
    Flex 96-Channel Pipette 	Column 	2.16
    Flex 96-Channel Pipette 	Single, row 	2.20
    Flex 8-Channel Pipettes 	Single, partial column 	2.20
    96-Channle可以行、列、甚至可以单孔；8-channel可以列、单行（也就是不能横着点）
    '''
    
    # 5. Nozzle layouts
    '''
    Use the configure_nozzle_layout() method to choose how many tips a pipette will pick up. The method's required style parameter only accepts special layout constants. You must import these constants at the top of your protocol, or you won't be able to configure the pipette for partial tip pickup.

    At minimum, import the API from the opentrons package:
    from opentrons import protocol_api
    This import statement lets you configure a layout with a parameter like style=protocol_api.COLUMN.
    
    For greater convenience, also import the individual layout constants that you plan to use in your protocol:
    from opentrons.protocol_api import COLUMN, ALL
    This more specific import statement lets you configure a layout with a parameter like style=COLUMN. However, you wouldn't be able to set style=ROW without also importing that constant.（这就是一开始犯的错误，直接用"ALL"写在里面）
    听起来很费劲是吧，想想
    import numpy as np
    from numpy import ndarray
    是不是就好理解很多了
    The examples in the sections below use the shorter style and show the other required parameters of configure_nozzle_layout().
    '''
    # 6. Column layout
    #Here is the start of a protocol that imports the COLUMN and ALL layout constants, loads a 96-channel pipette, and sets it to pick up a single column of tips.
    #bug太多了，还是老老实实跟着一步一步来吧，别想脑筋急转弯了
    partial_rack = protocol.load_labware(
        load_name="opentrons_flex_96_tiprack_1000ul",
        location="D3",label="partial_rack_D3"
        )
    partial_rack_1 = protocol.load_labware(
        load_name="opentrons_flex_96_tiprack_1000ul",
        location="C2",label="partial_rack_C2"
        )
    trash = protocol.load_trash_bin("A3")
    '''First, we’ve given a special name to the tip rack, partial_rack. You can name your tip racks whatever you like, but if you’re using a 96-channel pipette for full pickup and partial pickup in the same protocol, you’ll need to keep them separate. See Tip Rack Adapters below.
    
    在这里等我呢，比如现在的格局就不能用，会报错。果然像我这种人，不犯错就不知道这句话是什么意思。'''
    #pipette_1000.configure_nozzle_layout(COLUMN, start="A12", tip_racks=[tips_200])
    #PartialTipMovementNotAllowedError [line 90]: Error 2004 MOTION_PLANNING_FAILURE (PartialTipMovementNotAllowedError): Moving to Opentrons Flex 96 Tip Rack 200 µL in slot C3 with A12 nozzle partial configuration will result in collision with items in deck slot C2.
    #当你设置 configure_nozzle_layout(COLUMN, start="A12", ...) 时，移液器仅使用最右侧（第12列）的8个通道。为了对准 C3 槽位中 tips_200 的第12列吸头，移液器的枪头主体（或部分结构）会向左悬伸，越过 C3 的边界进入 C2 槽位的上方空间。由于 C2 槽位放置了 tips_50（有一定高度），系统检测到潜在的碰撞，因此阻止了该动作。
    
    pipette = protocol.load_instrument("flex_96channel_1000")
    '''Next, we load the 96-channel pipette. Note that load_instrument() only has a single argument. The 96-channel pipette occupies both mounts, so mount is omissible.（所以这里要复习一下，96-channel的pipette是不能双通道的，即它一个就占了左右两通道） The tip_racks argument is always optional. But it would have no effect to declare it here, because every call to configure_nozzle_layout() resets the pipette’s InstrumentContext.tip_racks property.（这就是我说的后面还是要设置tip_rack的，所以不需要在最前面设置pipette的tip_rack）
    
    对于8-channel，partial column 还真的是PARTIAL_COLUMN，是个常量，我以为这个protialc是个修饰词，就没管'''
    
    pipette.configure_nozzle_layout(
        style=COLUMN,
        start="A12",
        tip_racks=[partial_rack]
        )
    #PARTIAL_COLUMN是不能从一个奇怪的位置起始的，所有起始的位置都有要求，详见下文。只有96-channel能从A12【或】H12这两个位置出发，8-channel只能从A1【或】H1开始
    '''
    Finally, we configure the nozzle layout, with three arguments.

    The style parameter directly accepts the COLUMN constant, since we imported it at the top of the protocol. 就是在最开头的from 库 import 常量 的时候
    The start parameter accepts a nozzle name, representing the primary nozzle in the layout, as a string. "A12" tells the pipette to use its rightmost column of nozzles for pipetting.（复习一下，要注意枪头盒的排布，免得占位）
    The tip_racks parameter tells the pipette which racks to use for tip tracking, just like adding tip racks when loading a pipette.
    
    In this configuration, pipetting actions will use a single column:'''
    pipette.pick_up_tip()  # picks up A1-H1 from tip rack，pipette悬在tiprack左方
    pipette.drop_tip()
    #pipette.return_tip()
    #还想偷鸡？开玩笑。一旦枪头被 pick_up_tip() 拿起过，它就永久被标记为“已使用”。即使你随后用 return_tip() 把它物理上放回了原位，软件也不会再自动把那个位置纳入“可用枪头”的队列中。
    #对于部分取头（Partial Tip Pickup），return_tip() 的限制更严格。官方文档明确指出：在部分取头模式下，你不能用 return_tip() 把枪头放回去（虽然 API 2.28 之后有所放宽，但追踪逻辑的核心问题依然存在）。原因是，像 96 通道在列模式下，它必须保证目标列前面的列是“物理上空”的，才能安全移动过去。你把枪头放回了第 1 列，物理上第 1 列是满的，软件逻辑上第 1 列是空的，这种矛盾直接导致了后续动作无法执行。
    pipette.pick_up_tip()  # picks up A2-H2 from tip rack
    pipette.drop_tip()
    
    
    pipette.configure_nozzle_layout(
        style=COLUMN,
        start="A1",
        tip_racks=[partial_rack_1]
        )#试试看这样是什么情况
    #然后报错，好好好
    #所以，有没有一种可能，是H12对准partial_rack_1的A1，这样整个pipette都悬空在tip_rack外，没法做到column都插到枪头
    #详情见endnote
    #2. 但 COLUMN+H12 连这个对法在几何上都不可能
    #COLUMN 的定义是“一个完整的喷嘴列（8 支同时取）”。含 H12 的喷嘴列只有枪的物理第 12 列（A12–H12）——和 start="A12" 是同一批喷嘴。而枪不能旋转，行对行对齐是强制的：H12 是前排喷嘴，只可能对准 H 行的孔。所以假如引擎支持 COLUMN+H12，它只能是“A12–H12 对准第 1 列、H12 对准 H1"——和 start="A12" 唯一的区别是参考喷嘴换成了前排那个。"H12 对准 A1”意味着 8 支喷嘴里 7 支悬在盒后缘外、只抓 1 支吸头——那不是 COLUMN 的语义（那是 SINGLE 干的事）。
    #另外，如果直接start="A1"，那相当于pipette的A1-H1对准的是tip_rack的A12-H12（这是写在api里的，你别管，你就记住，它就是这么规定的，具体的也看endnote） 
    '''所以最后你会发现我把C3的枪头盒放在了C2，就是防止碰撞操作台墙壁的事情发生'''
    pipette.pick_up_tip()  # picks up A12-H12 from tip rack，pipette悬在tiprack右方
    pipette.drop_tip()
    pipette.pick_up_tip()  # picks up A11-H11 from tip rack
    pipette.drop_tip()
    '''pick_up_tip() always accepts a location argument, regardless of nozzle configuration. Do not pass a value that would lead the pipette to line up over more tips in the rack than specified by the current layout. For example, setting COLUMN layout and then calling pipette.pick_up_tip(tip_rack["A2"]) on a full tip rack will lead to unexpected pipetting behavior and potential crashes.
    这句话是在警告你：当你用 configure_nozzle_layout() 限制了只使用移液器的部分喷嘴后，就不能在 pick_up_tip() 里随便指定一个“位置”。你指定的位置，必须保证移液器整个物理头部（包括那些没在用的喷嘴）在下降取头时，不会误触或撞到旁边多余的吸头。
    指定位置会触发悬伸：如果你手动指定 tip_rack["A2"]，移液器会把“主喷嘴”对准 A2。但为了对齐，它庞大的身躯可能会向左或向右悬伸出去，覆盖在相邻列（比如 A1 或 A3）的上方。
    满盒吸头的危险：如果旁边那些列里插满了吸头，移液器在下降取 A2 的吸头时，悬伸出来的金属部分就会直接压到或撞飞旁边的吸头，导致实验失败甚至设备损坏。'''
    
    #这时候就学到NEB protocol中的新知识
    pipette.reset_tipracks()#重置pipette状态，从A1开始。此时pipette的状态是配置了[partial_rack_1]，所以如果这里reset_tipracks()的话，会直接把partial_rack_1的枪头状态也重置。换句话说，我这里没重置partial_rack，是不是下次pipette用partial_rack的时候就还是从A3-H3开始？
    pipette.configure_nozzle_layout(
        style=COLUMN,
        start="A12",
        tip_racks=[partial_rack]
        )
    pipette.pick_up_tip()  # picks up A3-H3 from tip rack，确实！只对pipette挂载的那tip_rack集合进行重置
    pipette.drop_tip()
    '''def reset_tipracks(self) -> None:
    """Reload all tips in each tip rack and reset the starting tip."""
    for tiprack in self.tip_racks:
        tiprack.reset()          # ← 内部就是逐盒调用 reset()
    self.starting_tip = None     # ← 多做的这一步是关键差别
    '''
    partial_rack.reset()#重置枪头盒状态，会改变pipette状态吗？
    pipette.pick_up_tip()  # picks up A1-H1 from tip rack，同样改变pipette状态
    pipette.drop_tip()
    '''`pick_up_200()` 路线一（换人补货）为什么不用 `reset()`，而是 `del protocol.deck[slot]` + 重新 `load_labware`？`Labware.reset()` 的文档字符串里有一句明确警告：
    > *"If you need to physically replace an empty tip rack in the middle of your protocol, use `move_labware()` instead."*
    **物理换盒 = 换新 labware 对象**（NEB 的 del+load 等价于这个效果，还能让模拟器里重新显示满盒）；而 `reset()` 只改“账面”，它的设计用途是**枪头复用**——比如 `return_tip()` 把枪头放回盒子后，用 `reset()` 声明这盒又能用了。`pick_up_50()` 用的正是官方 `reset_tipracks()`，因为它场景简单：换完盒、全库重置、从头拿。
    
    详情请见endnote的两者比较
    '''
    partial_rack.reset()#重置枪头盒状态，认为枪头放满了
    partial_rack_1.reset()
    
    # 7. Row layout
    #Here is the start of a protocol that imports the ROW and ALL layout constants, loads a 96-channel pipette, and sets it to pick up a single row of tips.
    #还是和前面一样
    pipette.configure_nozzle_layout(
        style=ROW,
        start="H1",
        tip_racks=[partial_rack]
        )
    '''Setting start="H1" means the pipette will use its frontmost nozzles to pick up tips, starting from the back of the tip rack:'''
    pipette.pick_up_tip()  # picks up A1-A12 from tip rack，pipette悬在tiprack上方
    pipette.drop_tip()
    pipette.pick_up_tip()  # picks up B1-B12 from tip rack
    pipette.drop_tip()
    '''You can also set start="A1" to use the backmost nozzles and pick up from the front of the tip rack.'''
    pipette.configure_nozzle_layout(
        style=ROW,
        start="A1",
        tip_racks=[partial_rack_1]
        )
    pipette.pick_up_tip()  # picks up H1-H12 from tip rack，pipette悬在tiprack下方
    pipette.drop_tip()
    pipette.pick_up_tip()  # picks up G1-G12 from tip rack
    pipette.drop_tip()
    '''Consider the placement of your tip rack when choosing the start value for row pickup. The pipette cannot pick up from back to front (start="H1") on tip racks in row A of the deck, nor can it pick up from front to back (start="A1") on tip racks in row D of the deck. This is because the pipette can't move far enough backward or forward, respectively, to align over those tips. Use a different start value, or load the tip rack in row B or C.
    这就是我说的，如果放在靠边缘的枪头盒上，会碰壁，所以对96-channel的pipette要注意布局'''

    # 8. Single layout
    single_group=protocol.create_and_start_step_group("single layout要点")
    '''Single-tip pickup is available on both 8-channel and 96-channel pipettes. 8-channel pipettes can pick up a single tip with either the front or back nozzle. 96-channel pipettes can pick up a single tip with any of the corner nozzles.
    看到了吗，either 8-channel or 96-channel，都必须要用边上的孔（头尾/四角）做single layout'''
    '''Remember that only the A1 and H12 nozzles of the 96-channel pipette contain pressure sensors. Avoid using the A12 and H1 nozzles for single-tip pickup if you need to detect liquid presence within wells.
    这个更是重量级，A1和H12是有移液检测的，所以别的平台单孔的时候也需要去看那个通道是有液面检测的'''
    
    '''The start parameter sets the first and only nozzle used in the configuration. It also affects the order in which the pipette picks up tips. When using automatic tip tracking, single-tip configurations always consume all tips within a single column before proceeding to another column.
    Pipette type 	start well 	Pickup order
    8-channel 	A1 	Front to back, left to right
                    (H1 through A1, H2 through A2, …)
    8-channel 	H1 	Back to front, left to right
                    (A1 through H1, A2 through H2, …)
    96-channel 	A1 	Front to back, right to left
                    (H12 through A12, H11 through A11, …)
    96-channel 	H1 	Back to front, right to left
                    (A12 through H12, A11 through H11, …)
    96-channel 	A12 	Front to back, left to right
                    (H1 through A1, H2 through A2, …)
    96-channel 	H12 	Back to front, left to right
                    (A1 through H1, A2 through H2, …)
    有了前面的经验，现在知道这个顺序是怎么回事了吧。果然脑子不清醒的时候根本不能学习，其实很好理解的东西，如果困死懵懂的话，看一天都看不懂'''
    '''In certain conditions, tips in adjacent columns may cling to empty nozzles during single-tip pickup. You can avoid this by overriding automatic tip tracking to pick up tips row by row, rather than column by column. The code sample below demonstrates how to pick up tips this way.
    However, as with all partial tip layouts, be careful that you don't place the pipette in a position where it overlaps more tips than intended.
    这段话的核心意思是：在只用“单孔（SINGLE）”模式取枪头时，移液器的空喷嘴可能会因为物理干涉，把旁边列（或旁边孔）的枪头给“粘”起来或带歪。为了避免这种物理碰撞，官方建议你改变取头顺序（一行一行取，而不是一列一列取），并通过手动指定坐标（override automatic tip tracking）来控制。

    结合你之前遇到的 OutOfTipsError 和 return_tip() 问题，这段话其实是在讲物理悬伸和软件追踪之间的冲突。
    
    为什么会发生“枪头粘在空喷嘴上”？
    1.物理现实：当 96 通道移液器配置为 SINGLE（单孔取头）时，它其实只用一个喷嘴去戳枪头，但整个沉重的移液头依然悬在枪头盒上方。
    2.悬伸风险：假设你要取 A1 孔的枪头，移液器的某个边缘喷嘴对准了 A1，那么它庞大的金属头部可能会悬停在 B1 或 A2 的上方。
    3.“粘头”现象：因为 Opentrons 的枪头通常卡得比较紧，当移液器向下压取 A1 的枪头再抬起时，移液器金属外壳的摩擦力，可能会把紧挨着的 B1 或 A2 枪头给一起带起来，或者蹭歪。这会导致后续的移液操作彻底乱套。
    
    官方提供的“规避策略”
    为了尽量减少这种悬伸带来的物理干涉，官方给了一个巧妙的建议：改变取头顺序（逐行取，而非逐列取）。
    通常，自动追踪（pick_up_tip() 不带参数）是从左到右、一列一列地取。但如果改成从前往后、一行一行地取，移液器的移动轨迹和物理悬伸就会发生改变，从而避开最容易发生碰撞的区域。'''
    #Here is the start of a protocol that imports the SINGLE and ALL layout constants, loads an 96-channel pipette, and sets it to pick up a single tip.
    pipette.configure_nozzle_layout(
        style=SINGLE,
        start="A12"
    )#从枪头盒的左后方（即A1）开始取tip，这很重要，你看下tips_by_row的输出就知道了，因为后面的次序都是按照这个来的。
    #To pick up tips row by row, first construct a list of all wells in the tip rack ordered from A1, A2 … H11, H12. One way to do this is to use sum() to flatten the list of lists returned by Labware.rows():
    tips_by_row = sum(partial_rack.rows(), [])
    #Python 内置的 sum() 函数通常用来算数字，但如果你给它传一个空列表 [] 作为起始值（start），它就会执行列表拼接（list concatenation）。它会依次把 rows() 返回的每一个子列表，拼接进那个空列表里。所以最后可以看到，这是一个大列表，而不是一个8*12的小列表
    #Then pop items from the front of the list (index 0) and pass them as the location of pick_up_tip():
    # pick up A1 from tip rack
    pipette.pick_up_tip(location=tips_by_row.pop(0))
    pipette.drop_tip()
    # pick up A2 from tip rack
    pipette.pick_up_tip(location=tips_by_row.pop(0))
    pipette.drop_tip()
    '''这里有个很大的问题，因为前面按row取tip的时候已经把A，B两行给取完了，但是取single的时候依然是根据手动给的位置A1，A2来取的，相当于取了个寂寞
    
    一个好办法就是GPT教的，用has_tip做tip检查
    这里不能用for range哈，for range是属于贵贱都卖的类型，不管怎么结果都会在计数器上+1，所以不管取没取到，都会导致这一轮空掉，不信的话跑一次就知道了'''
    # 假设你要取 5 个枪头
    protocol.comment("----while has.tip----")
    tips_needed = 5
    while tips_needed > 0 and tips_by_row: #这里and tips_by_row特别重要
        tip_location = tips_by_row.pop(0)
        if tip_location.has_tip:
            pipette.pick_up_tip(location=tip_location)
            # ... 移液操作 ...
            pipette.drop_tip()
            tips_needed -= 1  # 成功取到一个，需求减一。这里很巧妙得用了减法，可以少一个变量
        else:
            # 什么都不做，continue 会自动回到 while 的开头
            # 并且因为前面已经 pop(0) 了，下一次循环就会取列表的下一个孔
            continue 
    '''防止死循环：别以为用while就没事了，如果列表里全是空孔，while 循环会一直运行。所以最好在 while 条件里加上 and tips_by_row（如写法一），确保列表空了就退出。'''
    single_group.end_group()
            
    # 9. Tip rack adapters¶
    '''
    You can use both partial and full tip pickup in the same protocol. When using both with a 96-channel pipette, you must load some tip racks directly on the deck, and some tip racks in a tip rack adapter.

    Do not use a tip rack adapter when performing partial tip pickup with a 96-channel pipette. Instead, place the tip rack on the deck. During partial tip pickup, the 96-channel pipette lowers onto the tip rack in an offset position. If the tip rack were in its adapter, the pipette could collide with the adapter's posts, which protrude above the top of the tip rack. If you configure the 96-channel pipette for partial pickup and then call pick_up_tip() on a tip rack that's loaded onto an adapter, the API will raise an error.
    如果96-channel用partial模式，即COLUMN, ROW, SINGLE模式，那就不能用tip adaptor，tip必须安装在deck上
    
    On the other hand, you must use the tip rack adapter for full rack pickup. If the 96-channel pipette is in a full layout, either by default or by configuring style=ALL, and you then call pick_up_tip() on a tip rack that's not in an adapter, the API will raise an error.
    另一方面，如果96-channel用ALL模式，那tip必须安装在tip adaptor上，不能放置在桌子上
    
    When switching between full and partial pickup, you may want to organize your tip racks into lists, depending on whether they're loaded on adapters or not.
    所以为了保证怎么翻都有面，就只能在deck上又装adaptor，又不用adaptor。'''
    tips_3 = protocol.load_labware(
        "opentrons_flex_96_tiprack_1000ul", "C1",
        adapter="opentrons_flex_96_tiprack_adapter"
    )
    tips_4 = protocol.load_labware(
        "opentrons_flex_96_tiprack_1000ul", "D1",
        adapter="opentrons_flex_96_tiprack_adapter"
    )
    partial_tip_racks = [partial_rack, partial_rack_1]
    full_tip_racks = [tips_3, tips_4]
    '''It's also good practice to keep separate lists of tip racks when using multiple partial tip pickup configurations (e.g., using both column 1 and column 12 in the same protocol). This improves positional accuracy when picking up tips. Additionally, use Labware Position Check in the Opentrons App to ensure that the partial configuration is well-aligned to the rack.'''
    #Now, when you configure the nozzle layout, you can reference the appropriate list as the value of tip_racks:
    pipette.configure_nozzle_layout(
        style=ROW,
        start="H1",
        tip_racks=partial_tip_racks
    )
    # partial pipetting commands go here
    pipette.pick_up_tip()
    pipette.drop_tip()
    
    pipette.configure_nozzle_layout(
        style=ALL,
        tip_racks=full_tip_racks
    )
    pipette.pick_up_tip()  # picks up full rack in C1
    pipette.drop_tip()
    
    #This keeps tip tracking consistent across each type of pickup. And it reduces the risk of errors due to the incorrect presence or absence of a tip rack adapter.
        

        
        
    
    