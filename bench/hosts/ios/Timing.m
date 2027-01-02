// This entry is only linked into disposable simulator measurements.
#import "SceneCounter.h"
#import "BloodViewController.h"
#include <time.h>

static uint64_t start, first, previous, frames[12], calls[12], callbacks[12];
static uint64_t connecting, opened, visible, activating, active;
static unsigned indexNow, recorded;
static BOOL done;

void recordDispatch(uint64_t elapsed) {
    if (recorded != indexNow || recorded >= 12) abort();
    calls[recorded++] = elapsed;
}

static uint64_t nanos(void) { return clock_gettime_nsec_np(CLOCK_UPTIME_RAW); }

// Pinned BloodViewController.m maps Tick and WantsFrame to 1.
// Keep the link active only until the thirteenth foreground submission.
uint32_t measureTurn(GBSceneCounter *owner, uint64_t epoch, uint32_t kind) {
    if (done) return 0;
    if (kind != 1 || !epoch) return 1;
    uint64_t now = nanos();
    if (owner.count != indexNow) abort();
    if (!indexNow) first = now - start;
    else frames[indexNow - 1] = now - previous;
    previous = now;
    if (indexNow < 12) {
        uint64_t before = nanos();
        BOOL (^increment)(void) = [owner incrementAction];
        if (!increment() || recorded != indexNow + 1) abort();
        callbacks[indexNow++] = nanos() - before;
        return 1;
    }
    done = YES;
    NSMutableArray *intervals = [NSMutableArray array], *dispatch = [NSMutableArray array];
    NSMutableArray *outer = [NSMutableArray array];
    for (int i = 0; i < 12; i++) {
        [intervals addObject:@(frames[i])];
        [dispatch addObject:@(calls[i])];
        [outer addObject:@(callbacks[i])];
    }
    NSDictionary *sample = @{@"first_ns":@(first), @"frame_ns":intervals, @"dispatch_ns":dispatch,
                             @"callback_ns":outer, @"connect_ns":@(connecting),
                             @"opened_ns":@(opened), @"visible_ns":@(visible),
                             @"activating_ns":@(activating), @"active_ns":@(active)};
    NSData *data = [NSJSONSerialization dataWithJSONObject:sample options:0 error:nil];
    NSString *path = [NSHomeDirectory() stringByAppendingPathComponent:@"Documents/turns.json"];
    if (![data writeToFile:path atomically:YES]) abort();
    return 0;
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
}

- (void)scene:(UIScene *)scene willConnectToSession:(UISceneSession *)session
      options:(UISceneConnectionOptions *)options {
    connecting = nanos() - start;
    _counter = [GBSceneCounter new];
    opened = nanos() - start;
    self.window = [[UIWindow alloc] initWithWindowScene:(UIWindowScene *)scene];
    self.window.rootViewController = [_counter makeController];
    [self.window makeKeyAndVisible];
    visible = nanos() - start;
}

- (void)sceneDidBecomeActive:(UIScene *)scene {
    activating = nanos() - start;
    if (![_counter observe:(UIWindowScene *)scene
                 controller:(BloodViewController *)self.window.rootViewController]) abort();
    active = nanos() - start;
}

- (void)sceneDidDisconnect:(UIScene *)scene {
    [_counter disconnect];
    self.window = nil;
}
@end

int main(int argc, char **argv) {
    start = nanos();
    @autoreleasepool {
        return UIApplicationMain(argc, argv, nil, NSStringFromClass(ProbeApp.class));
    }
}
