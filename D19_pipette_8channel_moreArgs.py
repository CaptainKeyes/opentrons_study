from opentrons import protocol_api

from opentrons.protocol_api import COLUMN, ALL, PARTIAL_COLUMN, ROW, SINGLE

metadata = {
    "protocolName": "D19:Partial Tip Pickup 8 channel",
    "author": "Your Name"
}#都是字典类型

requirements = {
    "robotType": "Flex",
    "apiLevel": "2.29"
}#都是字典类型


def run(protocol: protocol_api.ProtocolContext):
    partial_rack = protocol.load_labware(
        load_name="opentrons_flex_96_tiprack_1000ul",
        location="D3",label="partial_rack_D3"
        )
    partial_rack_1 = protocol.load_labware(
        load_name="opentrons_flex_96_tiprack_1000ul",
        location="C2",label="partial_rack_C2"
        )
    trash = protocol.load_trash_bin("A3")
    pipette = protocol.load_instrument(
        instrument_name="flex_8channel_1000",
        mount="left"
        )
    # 8. Single layout
    #有趣吧，开篇就是single layout，8-channel pipette是没有column style的，只有Single, partial column style。因为什么都不设置，默认情况下是ALL啊。
    '''Single-tip pickup is available on both 8-channel and 96-channel pipettes. 8-channel pipettes can pick up a single tip with either the front or back nozzle. 96-channel pipettes can pick up a single tip with any of the corner nozzles.
    看到了吗，either 8-channel or 96-channel，都必须要用边上的孔（头尾/四角）做single layout
    Remember that only the A1 and H12 nozzles of the 96-channel pipette contain pressure sensors. Avoid using the A12 and H1 nozzles for single-tip pickup if you need to detect liquid presence within wells.
    这个更是重量级，A1和H12是有移液检测的，所以别的平台单孔的时候也需要去看那个通道是有液面检测的
    
    The start parameter sets the first and only nozzle used in the configuration. It also affects the order in which the pipette picks up tips. When using automatic tip tracking, single-tip configurations always consume all tips within a single column before proceeding to another column.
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
    
    In certain conditions, tips in adjacent columns may cling to empty nozzles during single-tip pickup. You can avoid this by overriding automatic tip tracking to pick up tips row by row, rather than column by column. The code sample below demonstrates how to pick up tips this way.
    However, as with all partial tip layouts, be careful that you don't place the pipette in a position where it overlaps more tips than intended.
    
    因为96-channel占了两通道，所以想学8-channel必须重新开一个新程序。'''
    #Here is the start of a protocol that imports the SINGLE and ALL layout constants, loads an 96-channel pipette, and sets it to pick up a single tip.
    pipette.configure_nozzle_layout(
        style=SINGLE,
        start="H1"
    )
    #To pick up tips row by row, first construct a list of all wells in the tip rack ordered from A1, A2 … H11, H12. One way to do this is to use sum() to flatten the list of lists returned by Labware.rows():
    tips_by_row = sum(partial_rack.rows(), [])
    #Then pop items from the front of the list (index 0) and pass them as the location of pick_up_tip():
    # pick up A1 from tip rack
    pipette.pick_up_tip(location=tips_by_row.pop(0))
    pipette.drop_tip()
    # pick up A2 from tip rack
    pipette.pick_up_tip(location=tips_by_row.pop(0))
    pipette.drop_tip()
    
    # 如果不用pop，也可以。但是感觉好像还不如用pop，这样就可以直接自动追踪哪个枪头已经用掉了：
    # 再配合上一节课的if tipposition.has_tip：
    # 这里注意，line59是用的start="H1"。所以下面row in ['A','B','C']，如果start="A1"，那么就是pipette的第一个孔对准A1 tip，这样的话，pipette的B-H就会对准tiprack的B-H，那一整排枪头都会被带起来，这样就会有问题。
    for row in ['A', 'B', 'C']: #对前2行取tip
        for col in range(1, 10):#注意range的范围，是第1-9列
            if partial_rack[f"{row}{col}"].has_tip:
                # 手动指定每一个孔位
                pipette.pick_up_tip(partial_rack[f"{row}{col}"])
                # 进行移液操作...
                pipette.drop_tip()
            else:
                continue
    
    with protocol.group_steps(name="tip抓取test", description="检测tip的抓取顺序，第10列是如何抓取的"):
        pipette.pick_up_tip(partial_rack) #由于line57没定义tip_rack，所以这里必须要定义，否则tip就是空；然后API会自动按列寻找下一个空的孔，即D1（而不是A10）
        pipette.drop_tip()
        for _ in range(50):
            pipette.pick_up_tip(partial_rack) #然后继续按列进行取tip
            pipette.drop_tip()
            #直到到第10列开始再从A10开始继续
    
    
    # 9. Partial column layout
    '''Partial column pickup is available on 8-channel pipettes only. Partial columns contain 2 to 7 consecutive tips in a single column. The pipette always picks up partial columns with its frontmost nozzles (start="H1").
    注意partial column只能以H1为主喷嘴
    
    To specify the number of tips to pick up, add the end parameter when calling configure_nozzle_layout(). Use the chart below to determine the ending nozzle (G1 through B1) for your desired number of tips.
    
    Number of tips 	2 	3 	4 	5 	6 	7
    end nozzle 	    G1 	F1 	E1 	D1 	C1 	B1
    
    When picking up 3, 5, 6, or 7 tips, extra tips will be left at the front of each column. You can use these tips with a different nozzle configuration, or you can manually re-rack them at the end of your protocol for future use.
    这里补充一下，是因为你如果取partial column取2，4，8个枪头的话，一列枪头就不会有剩下，但是取其余的枪头数，一列就会有剩余的枪头。所以opentrons提醒你别浪费。╭(╯^╰)╮'''
    with protocol.group_steps(name="api会自动找漏掉的tip，不要浪费"):
        protocol.comment("4_tips")
        pipette.configure_nozzle_layout(
            style=PARTIAL_COLUMN,
            start="H1",
            end="E1"
        )
        pipette.pick_up_tip(partial_rack_1) #显示的是A1-D1
        pipette.drop_tip()
        pipette.pick_up_tip(partial_rack_1) #显示的还是A1-D1
        pipette.drop_tip()
        #注意，这里partial column在模拟器上显示的时候是无法正常显示的，只能显示一整列的tip都没了
        protocol.comment("3_tips")
        pipette.configure_nozzle_layout(
            style=PARTIAL_COLUMN,
            start="H1",
            end="F1"
        )
        pipette.pick_up_tip(partial_rack_1) #显示的是A2-C2
        pipette.drop_tip()
        pipette.pick_up_tip(partial_rack_1) #显示的是A2-C2
        pipette.drop_tip()
        pipette.pick_up_tip(partial_rack_1) #显示的是A3-C3
        pipette.drop_tip()
        protocol.comment("5_tips")
        pipette.configure_nozzle_layout(
            style=PARTIAL_COLUMN,
            start="H1",
            end="D1"
        )
        pipette.pick_up_tip(partial_rack_1) #显示的是A3-E3
        pipette.drop_tip()
        pipette.pick_up_tip(partial_rack_1) #显示的是A4-E4
        pipette.drop_tip()
        pipette.pick_up_tip(partial_rack_1) #显示的是A5-E5
        pipette.drop_tip()
        protocol.comment("2_tips")
        pipette.configure_nozzle_layout(
            style=PARTIAL_COLUMN,
            start="H1",
            end="G1"
        )
        pipette.pick_up_tip(partial_rack_1) #显示的是A2-B2
        pipette.drop_tip()
        pipette.pick_up_tip(partial_rack_1) #显示的是A4-B4
        pipette.drop_tip()
        pipette.pick_up_tip(partial_rack_1) #显示的是A5-B5
        pipette.drop_tip()
        
    '''In certain conditions, tips in adjacent columns may cling to empty nozzles during partial-column pickup. You can avoid this by overriding automatic tip tracking to pick up tips row by row, rather than column by column. The code sample below demonstrates how to pick up tips this way.
    
    However, as with all partial tip layouts, be careful that you don't place the pipette in a position where it overlaps more tips than intended.
    
    还是老问题，如果担心列取样可能会碰到旁边列的枪头，那就和前面一样行取样。'''
    protocol.comment("4_tips")
    pipette.configure_nozzle_layout(
        style=PARTIAL_COLUMN,
        start="H1",
        end="E1"
    )
    #When pipetting in partial column configuration, remember that the frontmost channel of the pipette is its primary channel. To pick up tips across the back half of the rack, then across the front half of the rack, construct a list of that includes all and only the wells in row D and row H:
    tips_by_row = partial_rack_1.rows_by_name()["D"] + partial_rack_1.rows_by_name()["H"]
    #Then pop items from the front of the list (index 0) and pass them as the location of pick_up_tip():
    tip_needed=9
    while tip_needed >0 and tips_by_row:
        location=tips_by_row.pop(0)
        if location.has_tip:
            # 根据前面剩余的，应该是A6-D6~A12-D12,E6-H6
            pipette.pick_up_tip(location)
            # 但是实际上是，D6-A6~D12-A12,H4-E4~H5-E5，出bug了
            pipette.drop_tip()
            tip_needed -=1
        else :
            continue
    '''1.这里有个很大的问题哈，当pick_up_tip的时候，是对H行进行检测，那H1-H3已经被取完了，自然没枪头，但是H4还有枪头哈，所以其实是可以通过location.has_tip的检测的，那pipette就会自动去拾取tip了，即使这一列剩余的tip不足4个
    2.tip_needed=9，循环9次，都没问题，问题是A6-A12是执行7次，而不是6次，属实是数学没学好了。
    这两个问题都是需要重点注意的'''
    
    #To use the same configuration as above to transfer liquid from wells A1–D1 to wells A2–D2 on a plate, you must use the wells in row D as the source and destination targets:
    protocol.comment("transfer well location")
    plate=protocol.load_labware("axygen_96_wellplate_500ul", "C3")
    # pipette in 4-nozzle partial column layout
    pipette.configure_nozzle_layout(
        style=PARTIAL_COLUMN,
        start="H1",
        end="E1",
        tip_racks=[partial_rack_1]
    ) #典型的从上往下取tip，保证tiprack上方没遮挡，取A-D行
    #注意partial column只能以H1为主喷嘴，所以别想着什么start="A1"的事情了
    pipette.transfer(
        volume=100,
        source=plate["D1"],  # aspirate from A1-D1
        dest=plate["D2"],    # dispense into A2-D2
    )
    '''Do not move the pipette to row A of labware when in PARTIAL_COLUMN configuration! This is different than when pipetting to a full column, either with the 8-channel pipette in ALL configuration or with the 96-channel pipette in COLUMN configuration.

If you pipette to row A, the frontmost tip will move to row A and the other tips—further back in the layout—will hang over the back edge of the labware. They will not enter the correct wells and they will likely cause a crash.
    配置枪头盒的时候要注意，A行一定要小心，很容易就碰到工作站的边缘了
    
    具体的可以看Tip pickup and conflicts¶ 这一章节
    '''



    
    
    
    
    
    
    
    