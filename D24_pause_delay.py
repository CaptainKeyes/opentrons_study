from opentrons import protocol_api

metadata = {
    "protocolName": "D24:Utility Commands提醒人类",
    "author": "Your Name"
}#都是字典类型

requirements = {
    "robotType": "Flex",
    "apiLevel": "2.29"
}#都是字典类型


def run(protocol: protocol_api.ProtocolContext):
    #With utility commands, you can control various robot functions such as pausing or delaying a protocol, taking images with the built-in camera, turning robot lights on/off, and more. 
    #总不能让机器一直干活，人在旁边睡大觉吧。人也得干点活啊！！

    tips_50 = protocol.load_labware("opentrons_flex_96_tiprack_50ul","B2")
    tips_200 = protocol.load_labware("opentrons_flex_96_tiprack_200ul","B3")
    plate = protocol.load_labware("opentrons_96_wellplate_200ul_pcr_full_skirt","D2")
    plate_buffer = protocol.load_labware("axygen_96_wellplate_500ul","D1")
    chute = protocol.load_waste_chute()
    
    #1. Delay and resume
    #Call the ProtocolContext.delay() method to insert a timed delay into your protocol. This method accepts time increments in seconds, minutes, or combinations of both. Your protocol resumes automatically after the specified time expires.
    #This example delays a protocol for 10 seconds:
    protocol.delay(seconds=10)
    #This example delays a protocol for 5 minutes:
    protocol.delay(minutes=5)
    #This example delays a protocol for 5 minutes and 10 seconds:
    protocol.delay(minutes=5, seconds=10)
    '''
    大家还记得D9.py的timer吗？那两者之间的差别是什么呢？
    delay 是一条命令：执行到这行，整个协议停 10 秒，前后的工作被这 10 秒硬隔开。timer 是两条命令夹着别的工作：create_timer 返回时秒表已经在后台走，中间的准备工作零等待立即执行，到 wait_for_tasks 才检查——准备工作花了 7 秒就只再等 3 秒；花了 12 秒则立即通过，那 10 秒完全藏在了工作里面。
    三个实质差别
    1、时间线：delay 把等待花在原地；timer 把等待埋进后续工作里。你中间什么活都不插（比如上一轮你贴的实现），两者结果等价——timer 就成了“绕一圈的 delay”。
    2、可叠加：wait_for_tasks 收的是列表，而且 Task 不只来自 timer——你昨天见过的 start_set_temperature 也返回 Task。所以 2.27+ 上你可以同时启动“温度模块降温”和“TC 降温”两个后台任务，中间搬板，最后一口气 wait_for_tasks([t1, t2])——这是 delay 结构上做不到的“并行等待”。
    3、版本与接口：delay 是 2.0 老将、带 msg（你 custom_delay 的倒计时就建在 msg 上）；timer/wait 是 2.27 新 API、没有 msg 参数。
    一个必须警惕的坑
    timer 的灵活性换来一个静默失败风险：忘了写 wait_for_tasks，秒表照样走完、协议照样跑——孵化就等于没做，模拟器不报错。delay 不存在这个问题，因为等待和动作是同一条命令，删不掉。所以规则是：这段等待是“必须发生的”，用 delay；是“可以和工作重叠的”，才用 timer，并且 wait 必须写在依赖它的步骤之前。
    '''
    
    #2. Pause until resumed
    #Call the ProtocolContext.pause() method to stop a protocol at a specific step. Unlike a delay, pause() does not restart your protocol automatically. To resume, you'll respond to a prompt on the touchscreen or in the Opentrons App. This method also lets you specify an optional message that provides on-screen or in-app instructions on how to proceed. This example inserts a pause and includes a brief message:
    protocol.pause("Remember to get more pipette tips")
    #pause就体现出和timer的差别了，这就完全不一样了，需要人控制了。需要人在屏幕上点resume才能继续走程序。
    
    #3. Homing
    #Homing commands the robot to move the gantry（构台）, a pipette, or a pipette plunger to a defined position. For example, homing the gantry moves it to the back right of the working area. With the available homing methods you can home the gantry, home the mounted pipette and plunger, and home the pipette plunger. These functions take no arguments.
    #归位pipette的位置和活塞
    #To home the gantry, call ProtocolContext.home():
    protocol.home()
    #To home a specific pipette's Z axis and plunger, call InstrumentContext.home():
    pipette = protocol.load_instrument("flex_1channel_1000", "right")
    pipette.home()
    #To home a specific pipette's plunger only, you can call InstrumentContext.home_plunger():
    pipette = protocol.load_instrument("flex_1channel_1000", "right")
    pipette.home_plunger()
    #可以只校准活塞不校准位置
    
    #4. Comment
    #Call the ProtocolContext.comment() method if you want to write and display a brief message in the Opentrons App during a protocol run:
    protocol.comment("Hello, world!")

    #5. Capturing images
    #Use the capture_image() method to take an image during a protocol with the Flex or OT-2's built-in camera. You can use images to check on key protocol steps while spending more time away from the bench.
    #This example uses optional parameters to home the pipette, clearing the camera's view, and gives a custom name to the image file:
    protocol.capture_image(
        home_before=True,
        filename="deck_view"
    )
    #还能拍照片呢，确实没想到
    #Image filenames include your robot and protocol name, and a timestamp for when the image was taken. Here, the custom filename "deck_view" is added to the beginning of the filename, making it easier to find the exact image you're looking for.
    #You can further customize your images using the capture_image() method's optional parameters, including image resolution, zoom, brightness, and more. After a protocol run, access and download your images from the Recent Protocol Runs section of the Opentrons App's robot details page.
    #6. Rail lights
    #Call the ProtocolContext.set_rail_lights() method to turn the robot's rail lights on or off during a protocol. This method accepts Boolean True (lights on) or False (lights off) arguments. Rail lights are off by default.
    #NEB的protocol中也有写，报警灯
    #This example turns the rail lights on:
    protocol.set_rail_lights(True)
    #This example turns the rail lights off:
    protocol.set_rail_lights(False)
    #You can also check whether the rail lights are on or off in the protocol by using ProtocolContext.rail_lights_on. This property is True when lights are on and False when the lights are off.
    #有时候可以check一下，别到时候灯一直亮着，大晚上怪渗人的。
        
        
        
    