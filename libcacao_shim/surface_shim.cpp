/*
 * SPDX-FileCopyrightText: 2026 The WitAqua Project
 * SPDX-License-Identifier: Apache-2.0
 *
 * Surface::Surface(const sp<IGraphicBufferProducer>&, bool), which
 * libcacao_process_ctrl_gateway calls.  The constructor grew a third
 * parameter (the SurfaceControl handle) in android 12, which changed its
 * mangled name, so the two-argument one is simply gone.
 */

#include <gui/Surface.h>

#include <new>

namespace android {

// The blob allocates the object itself and only then calls the constructor,
// so the class has to still fit in what android 11 sized it at.  These are
// the operator new() arguments in front of the call, read out of
// libcacao_process_ctrl_gateway's ProcessCtrlGateway::createNativeWindow().
// If either of these ever trips, the shim has to hand out its own allocation
// instead of building in place, because overrunning that buffer would
// quietly corrupt the heap.
#if defined(__LP64__)
static_assert(sizeof(Surface) <= 0xe90, "Surface outgrew the blob's operator new(0xe90)");
#else
static_assert(sizeof(Surface) <= 0x798, "Surface outgrew the blob's operator new(0x798)");
#endif

// _ZN7android7SurfaceC1ERKNS_2spINS_22IGraphicBufferProducerEEEb
//
// The caller goes on to use the object as an ANativeWindow at a fixed offset
// (0x10 on 64 bit) and calls common.incRef through it.  That offset is just
// RefBase - vptr plus mRefs - which the Itanium primary-base rule keeps in
// front of the ANativeWindow subobject, so it holds as long as RefBase does
// not grow.
extern "C" void _ZN7android7SurfaceC1ERKNS_2spINS_22IGraphicBufferProducerEEEb(
        void* thiz, const sp<IGraphicBufferProducer>& bufferProducer, bool controlledByApp) {
    new (thiz) Surface(bufferProducer, controlledByApp);
}

}  // namespace android
