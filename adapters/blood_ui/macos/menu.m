// Counter fixture. AppKit and Blood retain their existing delegate and menu.
#import <AppKit/AppKit.h>
#include <stdint.h>

extern uint64_t blood_ui_post_event(uint64_t, uint64_t, uint64_t, int64_t, int64_t);

@interface GBCounterAction : NSObject
@property(nonatomic) uint64_t handle;
@property(nonatomic, weak) NSMenu *bar;
@property(nonatomic, weak) NSWindow *counter;
@property(nonatomic, weak) id<NSApplicationDelegate> owner;
@property(nonatomic, strong) NSMenuItem *item;
@property(nonatomic) BOOL pending;
@end

static GBCounterAction *installed;
@implementation GBCounterAction
- (void)increment:(id)sender {
    if (![NSThread isMainThread] || installed != self || self.item != sender ||
        NSApp.mainMenu != self.bar || NSApp.delegate != self.owner || self.pending) return;
    // Single outstanding command. Only the owner drains it after a turn.
    self.pending = YES;
    if (!blood_ui_post_event(self.handle, 60004, 0, 0, 0)) self.pending = NO;
}
@end

int32_t gb_menu_attach(uint64_t handle) {
    if (![NSThread isMainThread] || !handle || installed || !NSApp.delegate) return 0;
    NSMenu *bar = NSApp.mainMenu;
    NSMenu *menu = bar.itemArray.firstObject.submenu;
    if (!menu) return 0;
    GBCounterAction *action = [GBCounterAction new];
    for (NSWindow *window in NSApp.windows) {
        if (![window.title isEqualToString:@"Counter"]) continue;
        if (action.counter) return 0;
        action.counter = window;
    }
    if (!action.counter) return 0;
    action.bar = bar;
    action.owner = NSApp.delegate;
    action.handle = handle;
    action.item = [[NSMenuItem alloc] initWithTitle:@"Increment"
                                            action:@selector(increment:) keyEquivalent:@""];
    action.item.target = action;
    [menu addItem:action.item];
    installed = action;
    return 1;
}

int32_t gb_menu_attached(void) {
    if (![NSThread isMainThread] || !installed) return 0;
    return installed.bar && installed.owner && installed.bar == NSApp.mainMenu &&
        installed.owner == NSApp.delegate && installed.item.menu.supermenu == installed.bar;
}

// The same native window must survive both hide/restore cycles.
int32_t gb_menu_visible(void) {
    if (!gb_menu_attached() || !installed.counter) return -1;
    return installed.counter.isVisible ? 1 : 0;
}

int32_t gb_menu_press(void) {
    if (!gb_menu_attached()) return 0;
    NSMenu *menu = installed.item.menu;
    NSInteger index = [menu indexOfItem:installed.item];
    if (index < 0) return 0;
    [menu performActionForItemAtIndex:index];
    return installed.pending;
}

int32_t gb_menu_take(void) {
    if (!gb_menu_attached() || !installed.pending) return 0;
    installed.pending = NO;
    return 1;
}

void gb_menu_detach(void) {
    if (![NSThread isMainThread] || !installed) return;
    GBCounterAction *old = installed;
    installed = nil;
    old.handle = 0;
    old.item.target = nil;
    [old.item.menu removeItem:old.item];
}
