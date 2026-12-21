// Runs the real command parser, motion loop and SS8812T driver code on a PC.
#include <assert.h>
#include <math.h>
#define main firmware_entry
#include "../nema11.c"
#undef main
#include "../drive.c"

static int supply = 12000;
static bool attached, red, green, blue;
static unsigned tone;
void board_io_init(void) {}
void board_led(bool r, bool g, bool b) { red = r; green = g; blue = b; }
void board_buzzer(unsigned hz) { tone = hz; }
int board_vbus_mv(void) { return supply; }
int board_winding_raw(unsigned winding) { return 100 + (int)winding; }
bool board_power_detached(int mv) { return !attached && mv >= 0 && mv < 2000; }
bool board_temperature(int *value) { *value = 2300; return true; }
void board_pd_tick(int mv) {}
bool board_pd_request(unsigned volts) { return volts == 9 || volts == 12 || volts == 15 || volts == 20; }
unsigned board_pd_requested(void) { return 12; }
bool board_pd_ready(int mv) { return mv > 10800; }
const char *board_pd_error(void) { return NULL; }
unsigned board_pd_state(void) { return 5; }
unsigned board_pd_source_profiles(void) { return 4; }

static const char *send_line(const char *json)
{
    tx_length = tx_offset = 0;
    tx[0] = 0;
    assert(strlen(json) < sizeof(line));
    strcpy(line, json);
    command();
    assert(tx_length < sizeof(tx));
    return tx;
}
static void heartbeat(void) { send_line("{\"cmd\":\"heartbeat\"}"); }
static bool ok(const char *json) { return strstr(send_line(json), "\"ok\":true") != NULL; }
static bool bridge_on(void) { return pins[PB8] && pins[PB10]; }
static bool bridge_off(void) { return !pins[PB8] && !pins[PB10] && !tim1.CH3CVR && !tim1.CH4CVR; }

// Signed winding current in percent, decoded the way the SS8812T datasheet does.
static void winding(double *a, double *b)
{
    static const double percent[4] = {100, 71, 38, 0};
    uint32_t w = gpiob.BSHR, high = w & 0xffff;
    assert((high | w >> 16) == COIL_PINS && !(high & w >> 16)); // all six pins, once, in one write
    *a = percent[(high >> 6 & 1) | (high >> 1 & 1) << 1] * (high >> 9 & 1 ? 1 : -1);
    *b = percent[(high >> 4 & 1) | (high >> 3 & 1) << 1] * (high >> 7 & 1 ? 1 : -1);
}

#define JOG "{\"cmd\":\"jog\",\"id\":2,\"resolution\":\"full\",\"direction\":1,\"speed_sps\":100,\"acceleration_sps2\":250}"

int main(void)
{
    drive_init();
    assert((afio.PCFR1 & AFIO_PCFR1_TIM1_REMAP) >> 15 == 2); // channel 3 on PB11, channel 4 on PB12
    disable_driver("");
    vbus_mv = supply;
    temperature_ok = board_temperature(&temperature);
    update_led(funSysTick32());
    assert(bridge_off() && green && !red && !blue);

    // Coil sequence: a rotating vector, evenly spaced, close to constant length.
    for (int direction = 1; direction >= -1; direction -= 2) {
        double previous = NAN, turned = 0;
        unsigned start = drive_phase();
        for (int i = 0; i < 16; ++i) {
            double a, b;
            drive_advance(direction);
            winding(&a, &b);
            double angle = atan2(b, a) * 180 / M_PI, length = hypot(a, b);
            assert(length > 99 && length < 108);
            if (i) {
                double change = remainder(angle - previous, 360);
                assert(change * direction > 19 && change * direction < 26); // 22.5 degrees ideal
                turned += change;
            }
            previous = angle;
        }
        assert(fabs(turned) > 330 && drive_phase() == start);
    }

    // Current limit: the setting can never ask for more than the hardware ceiling.
    drive_current(DRIVE_MAX_MA);
    assert(tim1.CH3CVR == DRIVE_PWM_TOP && tim1.CH4CVR == DRIVE_PWM_TOP);
    drive_current(100000);
    assert(tim1.CH3CVR == DRIVE_PWM_TOP);
    double ceiling = 3.3 * 10 / 40 / (5 * .25);
    assert(ceiling <= .67 && fabs(ceiling * 1000 - DRIVE_MAX_MA) < 1);
    disable_driver("");
    assert(!ok("{\"cmd\":\"set_current\",\"id\":1,\"current_ma\":670}"));
    assert(!ok("{\"cmd\":\"set_current\",\"id\":1,\"current_ma\":99}"));
    assert(ok("{\"cmd\":\"set_current\",\"id\":1,\"current_ma\":330}") && run_ma == 330);

    // No motion without a heartbeat. Wake-up wait, then the chosen current.
    assert(!ok(JOG) && strstr(tx, "Browser heartbeat required") && bridge_off());
    systick.CNT = (UINT64_C(3) << 32) + 9000;
    heartbeat();
    assert(ok(JOG) && mode == CONTINUOUS && bridge_on() && slept_ms >= 1);
    assert(tim1.CH3CVR == DRIVE_PWM_TOP / 2 && tim1.CH4CVR == DRIVE_PWM_TOP / 2 && blue);
    unsigned before = drive_phase();
    systick.CNT += Ticks_from_Us(12000);
    motion_tick(funSysTick32());
    assert(position == 1 && drive_phase() == ((before + 1) & 15));
    assert(!ok("{\"cmd\":\"set_current\",\"id\":1,\"current_ma\":400}") && !ok("{\"cmd\":\"beep\",\"id\":1}"));

    // A driver fault turns the bridge off at once and shows red.
    fault_low = 1;
    motion_tick(funSysTick32());
    assert(mode == IDLE && bridge_off() && driver_fault && strstr(stop_reason, "SS8812T fault"));
    update_led(funSysTick32());
    assert(red && !green && !blue);
    assert(!ok(JOG) && bridge_off()); // still faulty at the next start
    fault_low = 0;
    assert(ok(JOG) && bridge_on() && !driver_fault);

    // Losing the motor supply stops the motor.
    vbus_mv = 5000;
    motion_tick(funSysTick32());
    assert(mode == IDLE && bridge_off() && !strcmp(stop_reason, "Motor power lost"));
    assert(!ok(JOG) && strstr(tx, "not ready"));
    vbus_mv = supply;

    // Overheating stops the motor, and a warm board cannot start it.
    assert(ok(JOG));
    temperature = 7500;
    motion_tick(funSysTick32());
    assert(mode == IDLE && bridge_off());
    temperature = 6000;
    assert(!ok(JOG));
    temperature = 2300;

    // The browser going away stops the motor after 1.5 s and needs a new heartbeat.
    heartbeat();
    assert(ok(JOG));
    systick.CNT += Ticks_from_Us(1500001);
    motion_tick(funSysTick32());
    assert(mode == IDLE && bridge_off() && !strcmp(stop_reason, "Browser heartbeat lost"));
    assert(!ok(JOG));

    // One full step is four quarter steps. Holding halves the current.
    int from = position;
    heartbeat();
    assert(ok("{\"cmd\":\"start\",\"id\":13,\"mode\":\"steps\",\"steps\":1,\"direction\":-1,"
              "\"resolution\":\"full\",\"speed_sps\":6,\"hold_position\":true}") && pulses_left == 4);
    for (int i = 0; i < 4; ++i) {
        systick.CNT += (uint32_t)(next_step - funSysTick32());
        heartbeat();
        motion_tick(funSysTick32());
    }
    assert(mode == HOLDING && bridge_on() && position == from - 4 && tim1.CH3CVR == DRIVE_PWM_TOP / 4);
    assert(!ok("{\"cmd\":\"start\",\"id\":14,\"mode\":\"steps\",\"steps\":1,\"direction\":1,\"resolution\":\"eighth\",\"speed_sps\":6}"));
    assert(ok("{\"cmd\":\"stop\",\"id\":16}") && bridge_off());

    assert(ok("{\"cmd\":\"beep\",\"id\":17}") && tone == 4000 && beeping);
    assert(ok("{\"cmd\":\"stop\",\"id\":18}") && !tone && !beeping);
    assert(ok("{\"cmd\":\"set_pd_voltage\",\"id\":19,\"voltage\":12}") && ok("{\"cmd\":\"set_pd_voltage\",\"id\":20,\"voltage\":20}") && !ok("{\"cmd\":\"set_pd_voltage\",\"id\":21,\"voltage\":28}"));
    send_line("status");
    assert(strstr(tx, "ch32x035_ss8812t_nema11") && strstr(tx, "\"current_limit_a\":0.33") && tx[tx_length - 1] == '\n');
    printf("telemetry %u of %zu bytes\n", tx_length, sizeof(tx));
    FILE *f = fopen("/tmp/telemetry.json", "w"); fwrite(tx, 1, tx_length, f); fclose(f);
    assert(ok("{\"cmd\":\"driver_status\",\"id\":21}"));
    attached = true;
    vbus_mv = 1500;
    assert(!ok("{\"cmd\":\"bootloader\",\"id\":22}") && !rebooting);
    attached = false;
    assert(ok("{\"cmd\":\"bootloader\",\"id\":23}") && rebooting);
    puts("NEMA11: coil sequence, current limit, faults, supply, temperature, heartbeat, hold, buzzer and bootloader checks passed");
}
