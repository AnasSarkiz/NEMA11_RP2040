#pragma once

#include <stdbool.h>
#include <stdint.h>

void board_io_init(void);
void board_led(bool red, bool green, bool blue);
void board_buzzer(unsigned hz);
int board_vbus_mv(void);
bool board_temperature(int *centic);
int board_winding_raw(unsigned winding);
bool board_power_detached(int vbus_mv);
void board_pd_tick(int vbus_mv);
bool board_pd_request(unsigned volts);
unsigned board_pd_requested(void);
bool board_pd_ready(int vbus_mv);
const char *board_pd_error(void);
unsigned board_pd_state(void);
unsigned board_pd_source_profiles(void);
