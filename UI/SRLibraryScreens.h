#import <UIKit/UIKit.h>
@class SRStore;
NS_ASSUME_NONNULL_BEGIN
/* Freezes tasks only. No native library dispatcher is connected. */
FOUNDATION_EXPORT UIViewController *SRLibraryController(SRStore *store, NSString *account,
    NSString * _Nullable (^currentAccount)(void), void (^openGroups)(void));
NS_ASSUME_NONNULL_END
