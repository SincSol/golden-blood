// Single-scene integration test. Keep the stale closure until the next activation.
#import "SceneCounter.h"
#import "BloodViewController.h"

// Only fixed markers enter the test sandbox. simctl stderr can be redirected by UIKit.
static void mark(const char *line) {
    NSString *path = [NSHomeDirectory() stringByAppendingPathComponent:@"Documents/scene.log"];
    FILE *log = fopen(path.fileSystemRepresentation, "a");
    if (!log) abort();
    fprintf(log, "GBProbe %s\n", line);
    if (fclose(log)) abort();
}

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
    mark("connecting");
    _counter = [GBSceneCounter new];
    BloodViewController *controller = [_counter makeController];
    UIWindowScene *screen = (UIWindowScene *)scene;
    self.window = [[UIWindow alloc] initWithWindowScene:screen];
    self.window.rootViewController = controller;
    [self.window makeKeyAndVisible];
    mark("visible");
}

- (void)sceneDidBecomeActive:(UIScene *)scene {
    if (!_first) {
        if (![_counter observe:(UIWindowScene *)scene
                     controller:(BloodViewController *)self.window.rootViewController]) abort();
        mark("observing");
        _first = [_counter incrementAction];
        if (_first != [_counter incrementAction] || !_first() || _counter.count != 1) abort();
        mark("active 1");
    } else if (_paused) {
        if (_first() || _counter.count != 1) abort();
        BOOL (^next)(void) = [_counter incrementAction];
        if (next == _first || !next() || _counter.count != 2) abort();
        mark("restored 1 stale-rejected 2");
        _paused = NO;
    }
}

- (void)sceneDidEnterBackground:(UIScene *)scene {
    _paused = YES;
    mark("background");
}

- (void)sceneDidDisconnect:(UIScene *)scene {
    [_counter disconnect];
    self.window = nil;
}
@end

int main(int argc, char **argv) {
    @autoreleasepool {
        mark("entry");
        return UIApplicationMain(argc, argv, nil, NSStringFromClass(ProbeApp.class));
    }
}
