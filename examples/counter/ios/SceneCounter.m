#import "SceneCounter.h"
#import "BloodViewController.h"
#include "Counter.h"

// The pinned callback table has no context parameter for open. Reserve one
// controller for this single-window example. Neither weak slot retains UIKit.
static __weak GBSceneCounter *sampleOwner;
static __weak BloodViewController *sampleController;
static uint64_t liveSurface;

@interface GBSceneCounter ()
- (uint64_t)surfaceOwner;
- (uint64_t)surfaceEpoch;
@end

static uint64_t openView(const uint8_t *bytes, size_t length) {
    (void)bytes;
    if (!NSThread.isMainThread || length || liveSurface || !sampleController) return 0;
    uint64_t owner = [sampleOwner surfaceOwner];
    if (!owner) return 0;
    liveSurface = gb_view_open(owner);
    return liveSurface;
}

static bool closeView(uint64_t handle) {
    if (!NSThread.isMainThread || !handle || handle != liveSurface) return false;
    if (!gb_view_close(handle)) return false;
    liveSurface = 0;
    return true;
}

static uint32_t receiveView(uint64_t handle, uint32_t kind, uint32_t mods,
                            int32_t a, int32_t b, uint64_t now, bool reduced,
                            const uint8_t *text, size_t length) {
    (void)reduced; (void)text; (void)length; // The example has no editor or custom motion.
    if (!NSThread.isMainThread || !handle || handle != liveSurface) return 0;
    GBSceneCounter *owner = sampleOwner;
    if (!owner || !sampleController) return 0;
    uint64_t epoch = [owner surfaceEpoch];
    uint32_t requests = gb_view_event(handle, epoch, kind, mods, a, b, now);
#ifdef GB_TIMING
    extern uint32_t measureTurn(GBSceneCounter *, uint64_t, uint32_t);
    requests |= measureTurn(owner, epoch, kind);
#endif
    return requests;
}

@implementation GBSceneCounter {
    uint64_t _owner;
    uint64_t _epoch;
    __weak UIWindowScene *_scene;
    __weak BloodViewController *_controller;
    BOOL _observing;
    BOOL (^_action)(void);
}

- (instancetype)init {
    if (![NSThread isMainThread]) return nil;
    if ((self = [super init])) {
        _owner = gb_scene_open();
        if (!_owner) return nil;
    }
    return self;
}

- (uint64_t)surfaceOwner { return _owner; }
- (uint64_t)surfaceEpoch {
    if (!_scene || _controller != sampleController ||
        _controller.viewIfLoaded.window.windowScene != _scene) return 0;
    return _epoch;
}

- (BloodViewController *)makeController {
    if (!NSThread.isMainThread || _observing || sampleController || liveSurface) return nil;
    BloodIosCallbacks callbacks = {
        .open = openView, .close = closeView, .event = receiveView,
        .last_trap_code = blood_last_trap_code, .last_trap_msg = blood_last_trap_msg
    };
    BloodViewController *controller = [[BloodViewController alloc] initWithCallbacks:&callbacks];
    sampleOwner = self;
    sampleController = controller;
    return controller;
}

- (BOOL)observe:(UIWindowScene *)scene controller:(BloodViewController *)controller {
    if (![NSThread isMainThread] || _observing || !scene || !controller ||
        (controller == sampleController && sampleOwner != self) ||
        (sampleOwner == self && sampleController && controller != sampleController) ||
        controller.viewIfLoaded.window.windowScene != scene ||
        scene.activationState == UISceneActivationStateUnattached) return NO;
    _scene = scene;
    _controller = controller;
    _observing = YES;
    NSNotificationCenter *center = NSNotificationCenter.defaultCenter;
    [center addObserver:self selector:@selector(resume:) name:UISceneWillEnterForegroundNotification object:scene];
    [center addObserver:self selector:@selector(pause:) name:UISceneDidEnterBackgroundNotification object:scene];
    [center addObserver:self selector:@selector(lost:) name:UISceneDidDisconnectNotification object:scene];
    if (scene.activationState != UISceneActivationStateBackground) {
        _epoch = gb_scene_resume(_owner, 1);
        if (!_epoch) { [self disconnect]; return NO; }
    }
    return YES;
}

- (void)resume:(NSNotification *)note {
    if (_observing && note.object == _scene && _controller && !_epoch)
        _epoch = gb_scene_resume(_owner, 1);
}

- (void)pause:(NSNotification *)note {
    if (_observing && note.object == _scene && _epoch && gb_scene_pause(_owner, _epoch)) {
        _action = nil;
        _epoch = 0;
    }
}

- (void)lost:(NSNotification *)note {
    if (_observing && note.object == _scene) [self disconnect];
}

- (BOOL (^)(void))incrementAction {
    NSAssert(NSThread.isMainThread, @"Scene actions belong to the main thread");
    if (!_epoch) return ^BOOL { return NO; };
    if (_action) return _action;
    __weak GBSceneCounter *weakOwner = self;
    const uint64_t epoch = _epoch;
    _action = ^BOOL {
        if (!NSThread.isMainThread) return NO;
        GBSceneCounter *owner = weakOwner;
        if (!owner || owner->_epoch != epoch) return NO;
        UIWindowScene *scene = owner->_scene;
        if (!scene || owner->_controller.viewIfLoaded.window.windowScene != scene) return NO;
#ifdef GB_TIMING
        // The paired simulator build also times this same dispatch inside Blood.
        extern void recordDispatch(uint64_t);
        uint64_t elapsed = gb_scene_step(owner->_owner, epoch);
        if (elapsed == UINT64_MAX) return NO;
        recordDispatch(elapsed);
        return YES;
#else
        return gb_scene_increment(owner->_owner, epoch);
#endif
    };
    return _action;
}

- (uint64_t)count {
    NSAssert(NSThread.isMainThread, @"Read the count on the main thread");
    return gb_scene_count(_owner);
}

- (void)disconnect {
    NSAssert(NSThread.isMainThread, @"Disconnect on the main thread");
    if (_epoch) {
        BOOL retired = gb_scene_pause(_owner, _epoch);
        NSAssert(retired, @"The attached scene must retire");
        if (!retired) return;
        _epoch = 0;
    }
    _action = nil;
    [NSNotificationCenter.defaultCenter removeObserver:self];
    _observing = NO;
    _controller = nil;
    _scene = nil;
}

- (void)dealloc {
    [self disconnect];
    if (_owner) gb_scene_drop(_owner);
}
@end
