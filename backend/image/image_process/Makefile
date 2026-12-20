# Build the filter program:        make
# Build it without dependencies:   make LDFLAGS=-static   (Linux, used for deployment)
CFLAGS = -std=c11 -O2 -Wall -Wextra

filter: filter.c helpers.c helpers.h bmp.h
	$(CC) $(CFLAGS) -o filter filter.c helpers.c $(LDFLAGS)

.PHONY: clean
clean:
	rm -f filter
