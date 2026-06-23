from _typeshed import Incomplete
from ctypes import Structure, cast as cast
from enum import Enum

class PASSTHRU_MSG(Structure):
    DataSize: Incomplete
    def setData(self, data: bytes): ...
    def getData(self): ...

class SCONFIG(Structure): ...

class SCONFIG_LIST(Structure):
    NumOfParams: Incomplete
    ConfigPtr: Incomplete
    def __init__(self, values) -> None: ...

class J2534:
    dllPassThruOpen: Incomplete
    dllPassThruClose: Incomplete
    dllPassThruConnect: Incomplete
    dllPassThruDisconnect: Incomplete
    dllPassThruReadMsgs: Incomplete
    dllPassThruWriteMsgs: Incomplete
    dllPassThruStartPeriodicMsg: Incomplete
    dllPassThruStopPeriodicMsg: Incomplete
    dllPassThruReadVersion: Incomplete
    dllPassThruGetLastError: Incomplete
    dllPassThruStartMsgFilter: Incomplete
    dllPassThruIoctl: Incomplete
    hDLL: Incomplete
    rxid: Incomplete
    txid: Incomplete
    txFlags: Incomplete
    connectFlags: Incomplete
    logger: Incomplete
    def __init__(self, windll, rxid, txid, extid) -> None: ...
    def PassThruOpen(self, pDeviceID: Incomplete | None = None): ...
    def PassThruConnect(self, deviceID, protocol, baudrate, pChannelID: Incomplete | None = None): ...
    def PassThruClose(self, DeviceID): ...
    def PassThruDisconnect(self, ChannelID): ...
    def PassThruReadMsgs(self, ChannelID, protocol, pNumMsgs: int = 1, Timeout: int = 20): ...
    def PassThruWriteMsgs(self, ChannelID, Data, protocol, pNumMsgs: int = 1, Timeout: int = 1000): ...
    def PassThruStartPeriodicMsg(self, ChannelID, Data, MsgID: int = 0, TimeInterval: int = 100): ...
    def PassThruStopPeriodicMsg(self, ChannelID, MsgID): ...
    def PassThruReadVersion(self, DeviceID): ...
    def PassThruGetLastError(self): ...
    def PassThruIoctl(self, Handle, IoctlID, ioctlInput: Incomplete | None = None, ioctlOutput: Incomplete | None = None): ...
    def PassThruStartMsgFilter(self, ChannelID, protocol): ...

class Error_ID(Enum):
    ERR_SUCCESS = ...
    STATUS_NOERROR = ...
    ERR_NOT_SUPPORTED = ...
    ERR_INVALID_CHANNEL_ID = ...
    ERR_INVALID_PROTOCOL_ID = ...
    ERR_NULL_PARAMETER = ...
    ERR_INVALID_IOCTL_VALUE = ...
    ERR_INVALID_FLAGS = ...
    ERR_FAILED = ...
    ERR_DEVICE_NOT_CONNECTED = ...
    ERR_TIMEOUT = ...
    ERR_INVALID_MSG = ...
    ERR_INVALID_TIME_INTERVAL = ...
    ERR_EXCEEDED_LIMIT = ...
    ERR_INVALID_MSG_ID = ...
    ERR_DEVICE_IN_USE = ...
    ERR_INVALID_IOCTL_ID = ...
    ERR_BUFFER_EMPTY = ...
    ERR_BUFFER_FULL = ...
    ERR_BUFFER_OVERFLOW = ...
    ERR_PIN_INVALID = ...
    ERR_CHANNEL_IN_USE = ...
    ERR_MSG_PROTOCOL_ID = ...
    ERR_INVALID_FILTER_ID = ...
    ERR_NO_FLOW_CONTROL = ...
    ERR_NOT_UNIQUE = ...
    ERR_INVALID_BAUDRATE = ...
    ERR_INVALID_DEVICE_ID = ...

class Protocol_ID(Enum):
    J1850VPW = 1
    J1850PWM = 2
    ISO9141 = 3
    ISO14230 = 4
    CAN = 5
    ISO15765 = 6
    SCI_A_ENGINE = 7
    SCI_A_TRANS = 8
    SCI_B_ENGINE = 9
    SCI_B_TRANS = 10
    J1850VPW_PS = 32768
    J1850PWM_PS = 32769
    ISO9141_PS = 32770
    ISO14230_PS = 32771
    CAN_PS = 32772
    ISO15765_PS = 32773
    J2610_PS = 32774
    SW_ISO15765_PS = 32775
    SW_CAN_PS = 32776
    GM_UART_PS = 32777
    CAN_XON_XOFF_PS = 32778
    ANALOG_IN_1 = 32779
    ANALOG_IN_2 = 32780
    ANALOG_IN_3 = 32781
    ANALOG_IN_4 = 32782
    ANALOG_IN_5 = 32783
    ANALOG_IN_6 = 32784
    ANALOG_IN_7 = 32785
    ANALOG_IN_8 = 32786
    ANALOG_IN_9 = 32787
    ANALOG_IN_10 = 32788
    ANALOG_IN_11 = 32789
    ANALOG_IN_12 = 32790
    ANALOG_IN_13 = 32791
    ANALOG_IN_14 = 32792
    ANALOG_IN_15 = 32793
    ANALOG_IN_16 = 32794
    ANALOG_IN_17 = 32795
    ANALOG_IN_18 = 32796
    ANALOG_IN_19 = 32797
    ANALOG_IN_20 = 32798
    ANALOG_IN_21 = 32799
    ANALOG_IN_22 = 32800
    ANALOG_IN_23 = 32801
    ANALOG_IN_24 = 32802
    ANALOG_IN_25 = 32803
    ANALOG_IN_26 = 32804
    ANALOG_IN_27 = 32805
    ANALOG_IN_28 = 32806
    ANALOG_IN_29 = 32807
    ANALOG_IN_30 = 32808
    ANALOG_IN_31 = 32809
    ANALOG_IN_32 = 32810

class Filter(Enum):
    PASS_FILTER = 1
    BLOCK_FILTER = 2
    FLOW_CONTROL_FILTER = 3

class ConnectFlags(Enum):
    NONE = 0
    CAN_29_BIT_ID = 256
    ISO9141_NO_CHECKSUM = 512
    CAN_ID_BOTH = 2048
    ISO9141_K_LINE_ONLY = 4096

class TxFlags(Enum):
    NONE = 0
    ISO15765_FRAME_PAD = 64
    ISO15765_ADDR_TYPE = 128
    CAN_29_BIT_ID = 256
    WAIT_P3_MIN_ONLY = 512
    SW_CAN_HV_TX = 1024
    SCI_MODE = 4194304
    SCI_TX_VOLTAGE = 8388608
    DT_PERIODIC_UPDATE = 268435456

class RxStatus(Enum):
    NONE = 0
    TX_MSG_TYPE = 1
    START_OF_MESSAGE = 2
    ISO15765_FIRST_FRAME = 2
    RX_BREAK = 4
    TX_INDICATION = 8
    TX_DONE = 8
    ISO15765_PADDING_ERROR = 16
    ISO15765_ADDR_TYPE = 128
    CAN_29_BIT_ID = 256
    SW_CAN_NS_RX = 262144
    SW_CAN_HS_RX = 131072
    SW_CAN_HV_RX = 65536

class Ioctl_ID(Enum):
    GET_CONFIG = 1
    SET_CONFIG = 2
    READ_VBATT = 3
    FIVE_BAUD_INIT = 4
    FAST_INIT = 5
    CLEAR_TX_BUFFER = 7
    CLEAR_RX_BUFFER = 8
    CLEAR_PERIODIC_MSGS = 9
    CLEAR_MSG_FILTERS = 10
    CLEAR_FUNCT_MSG_LOOKUP_TABLE = 11
    ADD_TO_FUNCT_MSG_LOOKUP_TABLE = 12
    DELETE_FROM_FUNCT_MSG_LOOKUP_TABLE = 13
    READ_PROG_VOLTAGE = 14
    DATA_RATE = 1
    LOOPBACK = 3
    NODE_ADDRESS = 4
    NETWORK_LINE = 5
    P1_MIN = 6
    P1_MAX = 7
    P2_MIN = 8
    P2_MAX = 9
    P3_MIN = 10
    P3_MAX = 11
    P4_MIN = 12
    P4_MAX = 13
    W1 = 14
    W2 = 15
    W3 = 16
    W4 = 17
    W5 = 18
    TIDLE = 19
    TINL = 20
    TWUP = 21
    PARITY = 22
    BIT_SAMPLE_POINT = 23
    SYNCH_JUMP_WIDTH = 24
    W0 = 25
    T1_MAX = 26
    T2_MAX = 27
    T4_MAX = 28
    T5_MAX = 29
    ISO15765_BS = 30
    ISO15765_STMIN = 31
    DATA_BITS = 32
    FIVE_BAUD_MOD = 33
    BS_TX = 34
    STMIN_TX = 35
    T3_MAX = 36
    ISO15765_WFT_MAX = 37
    CAN_MIXED_FORMAT = 32768
    J1962_PINS = 32769
    SW_CAN_HS_DATA_RATE = 32784
    SW_CAN_SPEEDCHANGE_ENABLE = 32785
    SW_CAN_RES_SWITCH = 32786
    ACTIVE_CHANNELS = 32800
    SAMPLE_RATE = 32801
    SAMPLES_PER_READING = 32802
    READINGS_PER_MSG = 32803
    AVERAGING_METHOD = 32804
    SAMPLE_RESOLUTION = 32805
    INPUT_RANGE_LOW = 32806
    INPUT_RANGE_HIGH = 32807

class Ioctl_Flags(Enum):
    TX_IOCTL_BASE = 458752
    TX_IOCTL_SET_DLL_DEBUG_FLAGS = 458753
    TX_IOCTL_DLL_DEBUG_FLAG_J2534_CALLS = 1
