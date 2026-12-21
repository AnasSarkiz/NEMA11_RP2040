#include "ch32fun.h"
#include "board_io.h"

// USB-PD negotiation follows firmware-c/nema8/board_io.c in tscircuit/motorcontrol.
#define USBPD_IMPLEMENTATION
#include "vendor/ch32fun/examples_x035/usbpd_sink/usbpd.h"

#define LED_R PA0 // common anode: low is on
#define LED_G PA1
#define LED_B PA2
#define BUZZER PA7 // TIM3 channel 2
#define CH_ISEN_A 4
#define CH_ISEN_B 5
#define CH_TEMP 6
#define CH_VBUS 8

static unsigned requested;
static bool sent;
static bool accepted;
static const char *pd_error;
static uint32_t requested_at;
static uint32_t last_pd_tick;

void board_led(bool red, bool green, bool blue)
{
    funDigitalWrite(LED_R, !red);
    funDigitalWrite(LED_G, !green);
    funDigitalWrite(LED_B, !blue);
}

void board_buzzer(unsigned hz)
{
    if (!hz) {
        TIM3->CH2CVR = 0;
        return;
    }
    unsigned top = 1000000u / hz;
    TIM3->ATRLR = top - 1;
    TIM3->CH2CVR = top / 2;
}

static int adc_read(unsigned channel)
{
    ADC1->RSQR3 = channel;
    ADC1->CTLR2 |= ADC_SWSTART;
    uint32_t start = SysTick->CNT;
    while (!(ADC1->STATR & ADC_EOC)) {
        if ((uint32_t)(SysTick->CNT - start) > Ticks_from_Us(100)) return -1;
    }
    return (int)(ADC1->RDATAR & 4095u);
}

int board_winding_raw(unsigned winding) { return adc_read(winding ? CH_ISEN_B : CH_ISEN_A); }

int board_vbus_mv(void)
{
    // 100k over 10k from the PWR connector, 3.3 V reference.
    int raw = adc_read(CH_VBUS);
    return raw < 0 ? -1 : raw * 3300 / 4095 * 11;
}

// 0.01 C at ADC codes 128, 256, ... 3968. 10k B3380 thermistor to ground, 10k to 3.3 V.
static const int16_t ntc[31] = {
    15456, 11857, 9959, 8678, 7710, 6929, 6271, 5699,
    5190, 4729, 4303, 3907, 3533, 3176, 2833, 2500,
    2174, 1853, 1534, 1214, 891, 561, 221, -134,
    -510, -915, -1361, -1868, -2472, -3249, -4432};

bool board_temperature(int *centic)
{
    int raw = adc_read(CH_TEMP);
    if (raw < 160 || raw > 3900) return false; // shorted, open, or far outside the working range
    unsigned i = (unsigned)raw / 128 - 1, part = (unsigned)raw % 128;
    if (i >= 30) return false;
    *centic = ntc[i] + (ntc[i + 1] - ntc[i]) * (int)part / 128;
    return true;
}

void board_io_init(void)
{
    board_led(false, false, false);
    funPinMode(LED_R, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(LED_G, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(LED_B, GPIO_CFGLR_OUT_10Mhz_PP);

    RCC->APB1PCENR |= RCC_APB1Periph_TIM3;
    TIM3->PSC = 47; // 1 MHz
    TIM3->ATRLR = 249;
    TIM3->CH2CVR = 0;
    TIM3->CHCTLR1 = TIM_OC2M_2 | TIM_OC2M_1 | TIM_OC2PE;
    TIM3->CCER = TIM_CC2E;
    TIM3->SWEVGR = TIM_UG;
    TIM3->CTLR1 = TIM_ARPE | TIM_CEN;
    funPinMode(BUZZER, GPIO_CFGLR_OUT_10Mhz_AF_PP);

    funPinMode(PA4, GPIO_CFGLR_IN_ANALOG);
    funPinMode(PA5, GPIO_CFGLR_IN_ANALOG);
    funPinMode(PA6, GPIO_CFGLR_IN_ANALOG);
    funPinMode(PB0, GPIO_CFGLR_IN_ANALOG);
    RCC->APB2PCENR |= RCC_ADC1EN;
    ADC1->CTLR3 = (ADC1->CTLR3 & ~ADC_CTLR3_CLK_DIV) | ADC_CTLR3_CLK_DIV_3;
    ADC1->SAMPTR2 = 7u << (3 * CH_ISEN_A) | 7u << (3 * CH_ISEN_B) | 7u << (3 * CH_TEMP) | 7u << (3 * CH_VBUS);
    ADC1->CTLR2 = ADC_ADON | ADC_EXTSEL;
    USBPD_Init(eUSBPD_VCC_3V3);
    // This board provides its own Rd resistors. Match WCH's floating GPIO
    // configuration and low attach comparator threshold for sink detection.
    funPinMode(PC14, GPIO_CFGLR_IN_FLOAT);
    funPinMode(PC15, GPIO_CFGLR_IN_FLOAT);
    USBPD->PORT_CC1 = (USBPD->PORT_CC1 & ~CC_CMP_MASK) | CC_CMP_22;
    USBPD->PORT_CC2 = (USBPD->PORT_CC2 & ~CC_CMP_MASK) | CC_CMP_22;
}

bool board_pd_request(unsigned volts)
{
    if (volts != 9 && volts != 12 && volts != 15 && volts != 20) return false;
    requested = volts;
    sent = accepted = false;
    pd_error = NULL;
    requested_at = SysTick->CNT;
    return true;
}

unsigned board_pd_requested(void) { return requested; }
const char *board_pd_error(void) { return pd_error; }
unsigned board_pd_state(void) { return USBPD_GetState(); }
unsigned board_pd_source_profiles(void) { return USBPD_GetCapabilities(NULL); }

bool board_power_detached(int vbus_mv)
{
    // Check both CC lines as well as the divider and negotiation state
    // before entering the ROM bootloader.
    return vbus_mv >= 0 && vbus_mv < 2000 && !accepted && USBPD_GetState() == eSTATE_IDLE &&
           !board_pd_source_profiles() && GetActiveCCLine() == eUSBPD_CCNONE;
}

bool board_pd_ready(int vbus_mv)
{
    // The divider sits on the connector side of the fuse. Allow 10 % for the
    // supply, the resistors and the 3.3 V reference. The driver's own
    // undervoltage lockout (8.2 V at most) guards the motor side.
    return accepted && vbus_mv >= (int)requested * 900 && vbus_mv <= (int)requested * 1100;
}

void board_pd_tick(int vbus_mv)
{
    uint32_t now = SysTick->CNT;
    if ((uint32_t)(now - last_pd_tick) < Ticks_from_Us(2000)) return;
    last_pd_tick = now;
    if (vbus_mv < 3500 && accepted) {
        USBPD_Reset();
        sent = accepted = false;
        pd_error = "PWR disconnected";
    }
    // Listen for a source even if the ADC sees no power. Ask for a higher
    // voltage only once the default 5 V is present.
    if (USBPD_SinkNegotiate() == eUSBPD_OK && vbus_mv >= 3500 && requested && !pd_error) {
        if (sent) {
            accepted = true;
        } else if (!(USBPD->CONTROL & PD_TX_EN)) {
            USBPD_SPR_CapabilitiesMessage_t *caps;
            size_t count = USBPD_GetCapabilities(&caps);
            pd_error = "PWR supply does not offer the selected USB-PD voltage";
            for (unsigned index = 0; index < count; ++index) {
                const USBPD_SourcePDO_t *pdo = &caps->Source[index];
                if (pdo->Header.PDOType != eUSBPD_PDO_FIXED ||
                    pdo->FixedSupply.VoltageIn50mV != requested * 20 ||
                    pdo->FixedSupply.MaxCurrentIn10mA < 50) continue;
                // Wait for a new Accept/PS_RDY rather than accepting the initial 5 V contract.
                s_instance.state = eSTATE_WAIT_ACCEPT;
                if (USBPD_SelectPDO(index, 0) == eUSBPD_OK) {
                    sent = true;
                    pd_error = NULL;
                }
                break;
            }
        }
    }
    if (requested && !pd_error && !board_pd_ready(vbus_mv) &&
        (uint32_t)(now - requested_at) > Ticks_from_Us(4500000)) {
        pd_error = vbus_mv >= 3500 ? "USB-PD contract or PWR voltage could not be verified" :
                   board_pd_source_profiles() ? "USB-PD source detected but PWR voltage is missing" :
                   "No USB-PD source detected on PWR";
    }
}
