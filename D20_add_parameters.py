from opentrons import protocol_api

metadata = {
    "protocolName": "D20:Defining Parameters 可视化界面",
    "author": "Your Name"
}#都是字典类型

requirements = {
    "robotType": "Flex",
    "apiLevel": "2.29"
}#都是字典类型

#-------------------Defining Parameters
#详情见Defining Parameters页面
'''
    variable_name ———— A unique name for referencing the parameter value elsewhere in the protocol.最重要，后面引用在protocol中的
    display_name ———— A label for the parameter shown in the Opentrons App or on the touchscreen.用来展示在界面中的
    description ———— An optional longer explanation of what the parameter does, or how its values will affect the execution of the protocol.不解释
    default ———— The value the parameter will have if the technician makes no changes to it during run setup.
    minimum and maximum ———— Allows free entry of any value within the range (inclusive).   Both values are required.   Can't be used at the same time as 【choices】.那么你大概可以猜到【choices】也是不能和【minimum and maximum】共取的
    choices ———— Provides a fixed list of values to choose from.  Each choice has its own display name and value（所以都要设置成字典类型）.  Can't be used at the same time as 【minimum and maximum】.我说什么来着
    unit ———— Optional, for numeric parameters with minimum and maximum only.   Displays after the number during run setup.就是单位
    从这里面发现一个什么，只有unit是optional的，其他都是必加的（除了minimum and maximum和choices，即数字和字符，是互斥的外）
'''

#Define add_parameters() before the run() function that contains protocol commands.
#The examples on this page assume the following definition, which uses the argument name parameters. The type specification of the argument is optional.
def add_parameters(parameters: protocol_api.ParameterContext):
    #1. Types of parameters
    #The API supports four types of parameters that correspond to Python built-in types: Boolean (bool), integer (int), floating point number (float), and string (str). It is not possible to mix types within a single parameter.
    #一共就四个类型，bool，int，float，str。
    
    #Starting in version 2.20, the API supports CSV files as parameters. All data contained in CSV parameters, including numeric data, is initially interpreted as strings. See Manipulating CSV Data for more information.这个就别想了，模拟机上没法用这功能。
    #2. Boolean parameters
    #Boolean parameters are True or False only.
    parameters.add_bool(
        variable_name="dry_run",
        display_name="Dry Run",
        description="Skip incubation delays and shorten mix steps.",
        default=False
    )
    #During run setup, the technician can toggle between the two values. In the Opentrons App, Boolean parameters appear as a toggle switch.
    
    #3. Integer parameters
    #Integer parameters either accept a range of numbers or a list of numbers. You must specify one or the other; you can't create an open-ended prompt that accepts any integer.
    #To specify a range, include minimum and maximum: 
    parameters.add_int(
        variable_name="volume1",
        display_name="Aspirate volume",
        description="How much to aspirate from each sample.",
        default=20,
        minimum=10,
        maximum=100,
        unit="µL"
    )
    #During run setup, the technician can enter any integer value from the minimum up to the maximum. Entering a value outside of the range will show an error. At that point, they can correct their custom value or restore the default value.
    #To specify a list of numbers, include choices. Each choice is a dictionary with entries for display name and value. The display names let you briefly explain the effect each choice will have.
    parameters.add_int(
        variable_name="volume2",
        display_name="Aspirate volume",
        description="How much to aspirate from each sample.",
        default=20,
        choices=[
            {"display_name": "Low (10 µL)", "value": 10},
            {"display_name": "Medium (20 µL)", "value": 20},
            {"display_name": "High (50 µL)", "value": 50},
        ]
    )
    #During run setup, the technician can choose from a menu of the provided choices.
    #如果选择choice，那就是说只能选10,20,50这几个选项
    parameters.add_int(
        variable_name="counts",
        display_name="Sample counts",
        description="How many samples do you have.",
        default=15,
        minimum=1,
        maximum=30
    )
    #这里就是选样品数量
    
    #4. Float parameters
    #Float parameters either accept a range of numbers or a list of numbers. You must specify one or the other; you can't create an open-ended prompt that accepts any floating point number.
    #“开放输入”说的不是小数位数，是数值范围。那句话的意思是——你不能创建一个“从负无穷到正无穷随便填”的浮点参数，必须给它限定 [minimum, maximum] 范围，或者用 choices 列固定选项。它限制的是“值能多大/多小”，跟“小数点后能写几位”完全无关。
    #Specifying a range or list is done exactly the same as in the integer examples above. The only difference is that all values must be floating point numbers. 
    #和add_int其实是完全一样的，只是它是float
    parameters.add_float(
        variable_name="volume3",
        display_name="Aspirate volume",
        description="How much to aspirate from each sample.",
        default=5.0,
        choices=[
            {"display_name": "Low (2.5 µL)", "value": 2.5},
            {"display_name": "Medium (5 µL)", "value": 5.0},
            {"display_name": "High (10 µL)", "value": 10.0},
        ]
    )
    parameters.add_float(
        variable_name="volume4",
        display_name="Aspirate volume",
        description="How much to aspirate from each sample.",
        default=5.0,
        minimum=2.5,
        maximum=10.0
    )
    
    #5. String parameters
    #String parameters only accept a list of values. You can't currently prompt for free text entry of a string value.
    #To specify a list of strings, include choices. Each choice is a dictionary with entries for display name and value. Only the display name will appear during run setup. 这个没话好说吧，必须是choice
    #A common use for string display names is to provide an easy-to-read version of an API load name. You can also use them to briefly explain the effect each choice will have.
    parameters.add_str(
        variable_name="pipette",
        display_name="Pipette type",
        choices=[
            {"display_name": "1-Channel 50 µL", "value": "flex_1channel_50"},
            {"display_name": "8-Channel 50 µL", "value": "flex_8channel_50"},
        ],
        default="flex_1channel_50",
    )
    #During run setup, the technician can choose from a menu of the provided choices.
    
    #6. CSV parameters
    #这一部分就不说了，模拟器上没法用，再见
    
#-------------------Using Parameter Values
#Once you've defined parameters, their values are accessible anywhere within the run() function of your protocol.
def run(protocol: protocol_api.ProtocolContext):
    
    tips_50 = protocol.load_labware("opentrons_flex_96_tiprack_50ul","C2")
    tips_200 = protocol.load_labware("opentrons_flex_96_tiprack_200ul","C3")

    plate = protocol.load_labware("corning_96_wellplate_360ul_flat","D1")
    plate_384 = protocol.load_labware("corning_384_wellplate_112ul_flat","D2") 
    
    trash = protocol.load_trash_bin("B3")
    #1. The params object
    '''
    Protocols with parameters have a ProtocolContext.params object, which contains the values of all parameters as set during run setup. Each attribute of params corresponds to the variable_name of a parameter.
    
    For example, consider a protocol that defines the above five parameters:
    add_bool with variable_name="dry_run"
    add_int with variable_name="volume1"
    add_int with variable_name="volume2"
    add_int with variable_name="counts"
    add_float with variable_name="volume3"
    add_float with variable_name="volume4"
    add_str with variable_name="pipette"
    '''
    #Then params will gain six attributes: params.dry_run, params.volume1, params.volume2, params.counts, params.volume3, params.volume4, params.pipette. You can use these attributes anywhere you want to access their values, including directly as arguments of methods.
    pipette_1chan = protocol.load_instrument(
        instrument_name=protocol.params.pipette,
        mount="left",
        tip_racks=[tips_50])
    
    pipette_1chan.transfer(protocol.params.volume3, plate["A2"], plate["A3"])
    pipette_1chan.pick_up_tip()
    if protocol.params.dry_run is False:
        pipette_1chan.mix(repetitions=4, volume=protocol.params.volume2,location=plate["B4"])
    #You can also save parameter values to variables with names of your choosing.
    #如果一个写了关键字，那所有参数都要写关键字。不能前面reptitions写了，volume写了，就location不写
    #Error: positional argument follows keyword argument 
    pipette_1chan.drop_tip()
    
    #2. Parameter types
    #Each attribute of params has the type corresponding to its parameter definition (except CSV parameters; see Manipulating CSV Data below). Keep in mind the parameter's type when using its value in different contexts.
    #Say you wanted to add a comment to the run log, stating how many samples the protocol will process. Since sample_count is an int, you'll need to cast it to a str or the API will raise an error.
    #意思是最好写个comment，把所有的parameter写出来，方便自己方便别人
    protocol.comment(
        "Processing " + str(protocol.params.counts) + " samples."
    )
    #Also be careful with int types when performing calculations: dividing an int by an int with the / operator always produces a float, even if there is no remainder. The sample count use case converts a sample count to a column count by dividing by 8—but it uses the // integer division operator, so the result can be used for creating ranges, slicing lists, and as int argument values without having to cast it in those contexts.
    
    
    