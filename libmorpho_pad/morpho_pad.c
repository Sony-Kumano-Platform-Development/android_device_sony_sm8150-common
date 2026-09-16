/*
 * Copyright (C) 2026 The WitAqua Project
 *
 * SPDX-License-Identifier: Apache-2.0
 *
 * libmorpho_dual_camera's bokeh path reads past the end of its own buffers.
 * mor_dc_BilateralUpsampler_upsample_twofold() finishes a row with a NEON
 * three-way deinterleaving load,
 *
 *   vld3.8 {d24, d25, d26}, [r4]
 *
 * which takes 24 bytes even when fewer are left, so the last iteration runs up
 * to three bytes past the buffer.  Reading a little more than is needed and
 * using only the lanes that matter is ordinary vectorisation and the output is
 * correct; the only thing it assumes is that those bytes are mapped.
 *
 * They used to be.  Scudo puts a guard page immediately after every secondary
 * (large) allocation, so when the block ends exactly on a page boundary the
 * read lands in PROT_NONE memory and takes the camera provider down:
 *
 *   signal 11 (SIGSEGV), fault addr 0x...000, tid excal:BokehComp
 *     mor_dc_BilateralUpsampler_upsample_twofold+4012
 *     mor_dc_DepthMapRefiner_crossFilter+1004
 *     mor_dc_DisparityEstimator_refineDisparity+286
 *
 * Whether it ends on a boundary depends on the size, which depends on the
 * aspect ratio - 16:9 is fine and 4:3 is not.
 *
 * Give the allocations that are big enough to get a guard page a little slack.
 * Small ones come from the primary allocator, which has no guard pages, so an
 * over-read there stays inside the heap and needs nothing.
 *
 * LD_PRELOAD would have been the obvious way in, but the provider's init
 * script gives it capabilities, so it execs with AT_SECURE set and the linker
 * drops LD_* out of the environment.  extract-files.py renames the three
 * allocator imports in the blob's .dynstr to the names below instead, which
 * also keeps this off every other allocation in the process.
 */

#include <stdlib.h>

/* Scudo hands anything from about this size to the secondary allocator. */
#define GUARDED_THRESHOLD (64 * 1024)
#define SLACK 64

static size_t pad(size_t size) {
    if (size >= GUARDED_THRESHOLD && size + SLACK > size) {
        return size + SLACK;
    }
    return size;
}

/* malloc */
void *wa_mal(size_t size) {
    return malloc(pad(size));
}

/*
 * calloc.  Padding the element count would round the slack up to a whole
 * element and would throw away the overflow check, so do the multiply here and
 * ask for one object of the padded size.  Going through malloc() and memset()
 * instead would be worse than useless: calloc() hands back fresh pages that
 * are already zero and never touches them, and the still image path allocates
 * buffers by the tens of megabytes.
 */
void *wa_cal(size_t n, size_t size) {
    if (n != 0 && size != 0) {
        if (n > (size_t)-1 / size) {
            return NULL;
        }
        size_t total = n * size;
        if (total >= GUARDED_THRESHOLD) {
            return calloc(1, pad(total));
        }
    }
    return calloc(n, size);
}

/* realloc */
void *wa_real(void *ptr, size_t size) {
    return realloc(ptr, pad(size));
}
