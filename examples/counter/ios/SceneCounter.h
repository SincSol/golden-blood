#import <UIKit/UIKit.h>

@class BloodViewController;

// The embedding app keeps this object across replacement scenes, on the main thread.
@interface GBSceneCounter : NSObject
// Single-window sample. Returns nil while the previous controller is alive.
- (BloodViewController *)makeController;
- (BOOL)observe:(UIWindowScene *)scene controller:(BloodViewController *)controller;
- (BOOL (^)(void))incrementAction;
- (uint64_t)count;
- (void)disconnect;
@end
