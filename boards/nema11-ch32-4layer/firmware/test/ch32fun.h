// Host stand-in for the parts of the CH32X035 that nema11.c and drive.c use.
#pragma once
#include <stdint.h>
#include <stdio.h>

static struct { uint64_t CNT; } systick;
static struct { uint32_t UID0, UID1, UID2; } chip_id;
static struct { uint32_t CTLR, PCFR1; } afio;
static struct { uint32_t APB2PCENR, APB1PCENR; } rcc;
static struct { uint32_t BSHR; } gpiob;
static struct { uint32_t PSC, ATRLR, CH3CVR, CH4CVR, CHCTLR2, CCER, BDTR, SWEVGR, CTLR1; } tim1;
#define SysTick (&systick)
#define ESIG (&chip_id)
#define AFIO (&afio)
#define RCC (&rcc)
#define GPIOB (&gpiob)
#define TIM1 (&tim1)
#define funSysTick32() ((uint32_t)SysTick->CNT)
#define Ticks_from_Us(us) ((us) * 48u)
#define mini_snprintf snprintf

enum { PA3, PB1, PB3, PB4, PB6, PB7, PB8, PB9, PB10, PB11, PB12, PIN_COUNT };
enum { USB_IRQn, GPIO_CFGLR_OUT_10Mhz_PP, GPIO_CFGLR_OUT_10Mhz_AF_PP, GPIO_CFGLR_IN_PUPD };
#define RCC_APB2Periph_TIM1 1u
#define RCC_APB2Periph_AFIO 2u
#define AFIO_PCFR1_TIM1_REMAP 0x38000u
#define AFIO_PCFR1_TIM1_REMAP_1 0x10000u
enum { TIM_OC3M_2, TIM_OC3M_1, TIM_OC3PE, TIM_OC4M_2, TIM_OC4M_1, TIM_OC4PE, TIM_CC3E, TIM_CC4E, TIM_MOE, TIM_UG, TIM_ARPE, TIM_CEN };
static int pins[PIN_COUNT], fault_low;
static unsigned slept_ms;
static void funDigitalWrite(int pin, int high) { pins[pin] = high; }
static int funDigitalRead(int pin) { return pin == PA3 ? !fault_low : pins[pin]; }
#define SystemInit() ((void)0)
#define funGpioInitAll() ((void)0)
#define funPinMode(pin, mode) ((void)0)
#define Delay_Ms(ms) (slept_ms += (ms))
#define funRebootToBootloader() ((void)0)
#define NVIC_DisableIRQ(irq) ((void)0)
#define NVIC_EnableIRQ(irq) ((void)0)
