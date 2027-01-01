#import "SceneCounter.h"
#import "BloodViewController.h"
#include "Counter.h"

@implementation GBSceneCounter {
    uint64_t _owner;
    uint64_t _epoch;
    __weak UIWindowScene *_scene;
    __weak BloodViewController *_controller;
    BOOL _observing;
}

- (instancetype)init {
    if (![NSThread isMainThread]) return nil;
    if ((self = [super init])) {
        _owner = gb_scene_open();
        if (!_owner) return nil;
    }
    return self;
}

- (BOOL)observe:(UIWindowScene *)scene controller:(BloodViewController *)controller {
    if (![NSThread isMainThread] || _observing || !scene || !controller ||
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
    if (_observing && note.object == _scene && _epoch && gb_scene_pause(_owner, _epoch))
        _epoch = 0;
}

- (void)lost:(NSNotification *)note {
    if (_observing && note.object == _scene) [self disconnect];
}

- (BOOL (^)(void))incrementAction {
    NSAssert(NSThread.isMainThread, @"Scene actions belong to the main thread");
    __weak GBSceneCounter *weakOwner = self;
    const uint64_t epoch = _epoch;
    return ^BOOL {
        GBSceneCounter *owner = weakOwner;
        if (!NSThread.isMainThread || !owner || !epoch || !owner->_scene ||
            owner->_controller.viewIfLoaded.window.windowScene != owner->_scene) return NO;
        return gb_scene_increment(owner->_owner, epoch);
    };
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
