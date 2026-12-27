CC = i686-w64-mingw32-gcc
CFLAGS = -O2 -Wall -Wextra -fno-ident -fno-builtin
LDFLAGS = -shared -nostdlib -e _DllMain@12 -Wl,--kill-at -Wl,--no-insert-timestamp -s
LIBS = -luser32 -lkernel32 -lgdi32

all: ke_scaler.dll

ke_scaler.dll: ke_scaler.c
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS) $(LIBS)

clean:
	@if [ -e ke_scaler.dll ]; then rm -- ke_scaler.dll; fi

.PHONY: all clean
