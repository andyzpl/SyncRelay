#import <Foundation/Foundation.h>

NS_ASSUME_NONNULL_BEGIN
/* Metadata-only admission; does not establish login, service readiness or send capability. */
FOUNDATION_EXPORT BOOL SRHostGateAllowsBootstrap(Class _Nullable (^ _Nullable resolver)(NSString *name));
NS_ASSUME_NONNULL_END
