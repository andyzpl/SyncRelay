#import <UIKit/UIKit.h>
@class SRStore, SRSourceCapture, SRSmallGroupSession;
NS_ASSUME_NONNULL_BEGIN
FOUNDATION_EXPORT NSString *const SRRelayStateChangedNotification;
FOUNDATION_EXPORT UIViewController *SRCreateCapturePreview(SRStore *store, SRSourceCapture *capture,
                                                          NSString *account, BOOL (^verifyAccount)(void), SRSmallGroupSession * _Nullable execution);
FOUNDATION_EXPORT UIViewController *SRCreatePlanList(SRStore *store, NSString *account, BOOL (^verifyAccount)(void), SRSmallGroupSession * _Nullable execution);
FOUNDATION_EXPORT UIViewController *SRActiveTasksController(SRStore *store, SRSmallGroupSession * _Nullable session, NSString *account, NSString * _Nullable (^currentAccount)(void));
FOUNDATION_EXPORT UIViewController *SRRunProgressController(SRStore *store, SRSmallGroupSession * _Nullable session, NSString *account, NSString * _Nullable (^currentAccount)(void), NSString *runID, BOOL readOnly);
FOUNDATION_EXPORT UIViewController *SRReadonlyHistoryController(SRStore *store, NSString *account, NSString * _Nullable (^currentAccount)(void));
NS_ASSUME_NONNULL_END
