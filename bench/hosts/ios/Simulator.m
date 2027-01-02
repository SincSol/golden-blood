// Single-scene integration test. Keep the stale closure until the next activation.
#import "SceneCounter.h"
#import "BloodViewController.h"

@interface ProbeApp : UIResponder <UIApplicationDelegate>
@end
@implementation ProbeApp
@end

@interface ProbeScene : UIResponder <UIWindowSceneDelegate>
@property(nonatomic, strong) UIWindow *window;
@end

@implementation ProbeScene {
    GBSceneCounter *_counter;
    BOOL (^_first)(void);
    BOOL _paused;
}

- (void)scene:(UIScene *)scene willConnectToSession:(UISceneSession *)session
      options:(UISceneConnectionOptions *)options {
    _counter = [GBSceneCounter new];
    BloodViewController *controller = [_counter makeController];
    UIWindowScene *screen = (UIWindowScene *)scene;
    self.window = [[UIWindow alloc] initWithWindowScene:screen];
    self.window.rootViewController = controller;
    [self.window makeKeyAndVisible];
    if (![_counter observe:screen controller:controller]) abort();
}

- (void)sceneDidBecomeActive:(UIScene *)scene {
    if (!_first) {
        _first = [_counter incrementAction];
        if (!_first() || _counter.count != 1) abort();
        fprintf(stderr, "GBProbe active 1\n");
    } else if (_paused) {
        if (_first() || _counter.count != 1) abort();
        BOOL (^next)(void) = [_counter incrementAction];
        if (!next() || _counter.count != 2) abort();
        fprintf(stderr, "GBProbe restored 1 stale-rejected 2\n");
        _paused = NO;
    }
}

- (void)sceneDidEnterBackground:(UIScene *)scene {
    _paused = YES;
    fprintf(stderr, "GBProbe background\n");
}

- (void)sceneDidDisconnect:(UIScene *)scene {
    [_counter disconnect];
    self.window = nil;
}
@end

int main(int argc, char **argv) {
    @autoreleasepool {
        return UIApplicationMain(argc, argv, nil, NSStringFromClass(ProbeApp.class));
    }
}
