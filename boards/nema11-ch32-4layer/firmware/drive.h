#pragma once

#include <stdbool.h>
#include <stdint.h>

// Current is set by two reference voltages:
//   I = VREF / (5 x 0.25 ohm),  VREF = 3.3 V x duty x 10k / (30k + 10k)
// so 100 % duty is 660 mA. The 11HS12-0674S is rated 670 mA per phase, and
// no software setting can go above its rating.
#define DRIVE_MAX_MA 660
#define DRIVE_MIN_MA 100
#define DRIVE_RUN_MA 500
#define DRIVE_PWM_TOP 480 // 48 MHz / 480 = 100 kHz, filtered by 7.5k x 100 nF

// The bridge has four current levels per phase (100, 71, 38 and 0 %), which
// gives quarter steps: 16 positions per electrical cycle.
#define DRIVE_MICROSTEPS 4

void drive_init(void);
void drive_current(unsigned milliamps);
bool drive_enable(void);
void drive_disable(void);
void drive_advance(int direction);
bool drive_fault(void);
unsigned drive_phase(void);
