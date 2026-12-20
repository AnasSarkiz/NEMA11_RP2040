# NEMA11: CH32X035G8R6 + SS8812T.   make deps && make && make test
.DEFAULT_GOAL := all
TARGET := nema11
TARGET_MCU := CH32X035
TARGET_MCU_PACKAGE := CH32X035G8R6
CH32FUN_COMMIT := a824204656710662c4cafcd716d2b484579260ec
CH32FUN_ROOT := vendor/ch32fun
CH32FUN := $(CH32FUN_ROOT)/ch32fun
ADDITIONAL_C_FILES := drive.c board_io.c $(CH32FUN_ROOT)/extralibs/fsusb.c
EXTRA_ELF_DEPENDENCIES := board_io.h drive.h funconfig.h usb_config.h
-include $(CH32FUN)/ch32fun.mk

.PHONY: all clean deps test
all: $(TARGET).bin
clean: cv_clean
deps:
	test -d $(CH32FUN_ROOT) || (git init -q $(CH32FUN_ROOT) && git -C $(CH32FUN_ROOT) fetch -q --depth 1 https://github.com/cnlohr/ch32fun.git $(CH32FUN_COMMIT) && git -C $(CH32FUN_ROOT) checkout -q FETCH_HEAD)
test:
	cc -std=gnu11 -Wall -Wextra -Wno-unused-parameter -fsanitize=address,undefined -Itest -o /tmp/nema11_test test/test_nema11.c -lm && /tmp/nema11_test
