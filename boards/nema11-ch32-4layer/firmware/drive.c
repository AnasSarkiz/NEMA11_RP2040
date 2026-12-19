#include "ch32fun.h"
#include "drive.h"

// Wiring: see index.circuit.tsx. nRESET shares the nSLEEP net, AENBL and
// BENBL share one net, and DECAY floats (mixed decay).
#define NFAULT PA3
#define PIN_BI1 3
#define PIN_AI1 1
#define PIN_BI0 4
#define PIN_AI0 6
#define PIN_BPHASE 7
#define PIN_ENABLE 8
#define PIN_APHASE 9
#define PIN_NSLEEP 10
#define B(n) (1u << (n))
#define COIL_PINS (B(PIN_AI0) | B(PIN_AI1) | B(PIN_APHASE) | B(PIN_BI0) | B(PIN_BI1) | B(PIN_BPHASE))

static unsigned phase;
static bool awake;

// I1:I0 codes: 0 = 100 %, 1 = 71 %, 2 = 38 %, 3 = bridge off.
// Quarter steps need 100, 92, 71, 38 and 0 %. 92 % is not available, so 100 % stands in.
static const uint8_t level[5] = {0, 0, 1, 2, 3};

// Level code and sign of cos(p x 22.5 degrees).
static unsigned cosine(unsigned p, bool *positive)
{
    p &= 15u;
    if (p > 8) p = 16 - p;
    *positive = p <= 4;
    return level[p <= 4 ? p : 8 - p];
}

static void write_coils(void)
{
    bool a_positive, b_positive;
    unsigned a = cosine(phase, &a_positive), b = cosine(phase + 12, &b_positive); // sin(x) = cos(x - 90)
    uint32_t set = (a & 1 ? B(PIN_AI0) : 0) | (a & 2 ? B(PIN_AI1) : 0) | (a_positive ? B(PIN_APHASE) : 0) |
                   (b & 1 ? B(PIN_BI0) : 0) | (b & 2 ? B(PIN_BI1) : 0) | (b_positive ? B(PIN_BPHASE) : 0);
    // One write, so both windings change together.
    GPIOB->BSHR = set | ((COIL_PINS & ~set) << 16);
}

void drive_init(void)
{
    GPIOB->BSHR = (B(PIN_ENABLE) | B(PIN_NSLEEP)) << 16;
    funPinMode(PB8, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(PB10, GPIO_CFGLR_OUT_10Mhz_PP);
    write_coils();
    funPinMode(PB1, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(PB3, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(PB4, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(PB6, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(PB7, GPIO_CFGLR_OUT_10Mhz_PP);
    funPinMode(PB9, GPIO_CFGLR_OUT_10Mhz_PP);
    // nFAULT is open drain with no resistor on the board.
    funDigitalWrite(NFAULT, 1);
    funPinMode(NFAULT, GPIO_CFGLR_IN_PUPD);

    // TIM1 remap 2 puts channel 3 on PB11 (A reference) and channel 4 on PB12 (B).
    RCC->APB2PCENR |= RCC_APB2Periph_TIM1 | RCC_APB2Periph_AFIO;
    AFIO->PCFR1 = (AFIO->PCFR1 & ~AFIO_PCFR1_TIM1_REMAP) | AFIO_PCFR1_TIM1_REMAP_1;
    TIM1->PSC = 0;
    TIM1->ATRLR = DRIVE_PWM_TOP - 1;
    TIM1->CH3CVR = TIM1->CH4CVR = 0;
    TIM1->CHCTLR2 = TIM_OC3M_2 | TIM_OC3M_1 | TIM_OC3PE | TIM_OC4M_2 | TIM_OC4M_1 | TIM_OC4PE;
    TIM1->CCER = TIM_CC3E | TIM_CC4E;
    TIM1->BDTR = TIM_MOE;
    TIM1->SWEVGR = TIM_UG;
    TIM1->CTLR1 = TIM_ARPE | TIM_CEN;
    funPinMode(PB11, GPIO_CFGLR_OUT_10Mhz_AF_PP);
    funPinMode(PB12, GPIO_CFGLR_OUT_10Mhz_AF_PP);
}

void drive_current(unsigned milliamps)
{
    if (milliamps > DRIVE_MAX_MA) milliamps = DRIVE_MAX_MA;
    TIM1->CH3CVR = TIM1->CH4CVR = milliamps * DRIVE_PWM_TOP / DRIVE_MAX_MA;
}

bool drive_fault(void)
{
    return awake && !funDigitalRead(NFAULT);
}

bool drive_enable(void)
{
    if (!awake) {
        write_coils();
        funDigitalWrite(PB10, 1);
        awake = true;
        Delay_Ms(5); // 1 ms driver wake-up, and the reference filter settles
    }
    if (drive_fault()) {
        drive_disable();
        return false;
    }
    funDigitalWrite(PB8, 1);
    return true;
}

void drive_disable(void)
{
    funDigitalWrite(PB8, 0);
    funDigitalWrite(PB10, 0);
    awake = false;
    TIM1->CH3CVR = TIM1->CH4CVR = 0;
}

void drive_advance(int direction)
{
    phase = (phase + (direction > 0 ? 1u : 15u)) & 15u;
    write_coils();
}

unsigned drive_phase(void) { return phase; }
