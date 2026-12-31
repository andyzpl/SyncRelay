#import <Foundation/Foundation.h>
#import <objc/runtime.h>
#import "Adapter/SRHostGate.h"
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>

/* Every fixture method aborts if invoked: admission must inspect metadata only. */
static id NeverInvoke(id self, SEL command, ...) {
    (void)self; (void)command; abort();
}
static Class Fixture(NSDictionary<NSString *, NSString *> *methods, BOOL meta) {
    static unsigned int sequence;
    Class type = objc_allocateClassPair(NSObject.class,
        [[NSString stringWithFormat:@"SRBootstrapFixture%u", ++sequence] UTF8String], 0);
    for (NSString *name in methods) {
        assert(class_addMethod(meta ? object_getClass(type) : type,
            NSSelectorFromString(name), (IMP)NeverInvoke, [methods[name] UTF8String]));
    }
    objc_registerClassPair(type);
    return type;
}
static BOOL Admit(NSDictionary<NSString *, id> *classes) {
    return SRHostGateAllowsBootstrap(^Class(NSString *name) { return classes[name]; });
}
int main(void) {
    @autoreleasepool {
        Class center = Fixture(@{@"getService:": @"@@:#"}, NO);
        assert(class_addMethod(object_getClass(center), NSSelectorFromString(@"defaultCenter"),
                              (IMP)NeverInvoke, "@@:"));
        NSDictionary *managerMethods = @{@"getSelfContact": @"@@:",
            @"getContactList:contactType:": @"@@:II", @"getContactByName:": @"@@:@"};
        NSDictionary *contactMethods = @{@"m_nsUsrName": @"@@:", @"m_nsNickName": @"@@:",
                                         @"m_nsChatRoomMemList": @"@@:"};
        NSMutableDictionary *classes = [@{@"MMServiceCenter": center,
            @"CContactMgr": Fixture(managerMethods, NO), @"CContact": Fixture(contactMethods, NO),
            @"MMNewSessionMgr": Fixture(@{@"GetUserNamesOnSessionList": @"@@:"}, NO)} mutableCopy];
        assert(Admit(classes));
        for (NSString *name in [classes.allKeys copy]) {
            id saved = classes[name]; [classes removeObjectForKey:name];
            assert(!Admit(classes)); classes[name] = saved;
        }
        assert(!SRHostGateAllowsBootstrap(nil));
        assert(!SRHostGateAllowsBootstrap(^Class(NSString *name) {
            (void)name; @throw @"fixture resolver failure";
        }));
        /* Wrong return, pointer/block/scalar argument and wrong arity all fail closed. */
        for (NSString *encoding in @[@"d@:", @"@?@:", @"@@:^v", @"@@:@?", @"@@:d", @"@@:@@"]) {
            id saved = classes[@"CContactMgr"];
            NSMutableDictionary *methods = [managerMethods mutableCopy];
            methods[@"getContactByName:"] = encoding;
            classes[@"CContactMgr"] = Fixture(methods, NO);
            assert(!Admit(classes)); classes[@"CContactMgr"] = saved;
        }
        for (NSString *encoding in @[@"@@:ff", @"@@:QQQ", @"@@:^vI"]) {
            NSMutableDictionary *methods = [managerMethods mutableCopy];
            methods[@"getContactList:contactType:"] = encoding;
            id saved = classes[@"CContactMgr"]; classes[@"CContactMgr"] = Fixture(methods, NO);
            assert(!Admit(classes)); classes[@"CContactMgr"] = saved;
        }
        for (NSString *name in contactMethods) {
            NSMutableDictionary *methods = [contactMethods mutableCopy];
            [methods removeObjectForKey:name]; id saved = classes[@"CContact"];
            classes[@"CContact"] = Fixture(methods, NO);
            assert(!Admit(classes)); classes[@"CContact"] = saved;
        }
        id saved = classes[@"MMServiceCenter"];
        classes[@"MMServiceCenter"] = Fixture(@{@"defaultCenter": @"@@:", @"getService:": @"@@:#"}, NO);
        assert(!Admit(classes)); classes[@"MMServiceCenter"] = saved;
        /* Inherited declarations remain valid. No bundle/version/login condition is applied. */
        Class child = objc_allocateClassPair(classes[@"CContact"], "SRBootstrapInheritedContact", 0);
        objc_registerClassPair(child); classes[@"CContact"] = child;
        assert(Admit(classes));
        puts("bootstrap host gate native tests passed");
    }
    return 0;
}
