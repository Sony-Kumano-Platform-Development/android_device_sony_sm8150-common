/*
 * SPDX-FileCopyrightText: 2026 The WitAqua Project
 * SPDX-License-Identifier: Apache-2.0
 *
 * android::MemoryHeapBase, as the cacao libraries knew it.
 *
 * It used to be "class MemoryHeapBase : public virtual BnMemoryHeap"; the
 * virtual went away in aosp 3fd092e785, a drive-by inside a fuzzer fix.  The
 * blobs never hardcode a layout - every one of the ten call sites reads the
 * virtual base offsets out of the object's vtable at run time - so all of them
 * break together on the class that no longer has those offsets, and all of
 * them work again on a class that does.  Hence a stand-in with the inheritance
 * put back, rather than ten patched call sites.
 *
 * The name is fourteen characters like the original so the mangled
 * constructor is the same length and can be swapped in the blob's .dynstr
 * (see extract-files.py).  Everything is handed to a real MemoryHeapBase so
 * the ashmem/memfd choice stays whatever the platform does today.
 */

#include <binder/MemoryHeapBase.h>


namespace android {

class __attribute__((visibility("default"))) SomcMemoryHeap : public virtual BnMemoryHeap {
  public:
    // Out of line on purpose: defined in the class body it is inline, and the
    // compiler is free to drop the symbol the blob has to link against.
    SomcMemoryHeap(size_t size, uint32_t flags, char const* name);

    int getHeapID() const override { return mHeap->getHeapID(); }
    void* getBase() const override { return mHeap->getBase(); }
    size_t getSize() const override { return mHeap->getSize(); }
    uint32_t getFlags() const override { return mHeap->getFlags(); }
    off_t getOffset() const override { return mHeap->getOffset(); }

  private:
    sp<MemoryHeapBase> mHeap;
};

SomcMemoryHeap::SomcMemoryHeap(size_t size, uint32_t flags, char const* name)
    : mHeap(sp<MemoryHeapBase>::make(size, flags, name)) {}

// The blob allocates the object before calling the constructor, with the size
// android 11 compiled in: operator new(0x70) on 64 bit, operator new(0x38) on
// 32 bit, read out of Cacao::getCaps().  Overrunning that would corrupt the
// heap, so pin it.
#if defined(__LP64__)
static_assert(sizeof(SomcMemoryHeap) <= 0x70, "SomcMemoryHeap outgrew the blob's operator new");
#else
static_assert(sizeof(SomcMemoryHeap) <= 0x38, "SomcMemoryHeap outgrew the blob's operator new");
#endif

}  // namespace android
