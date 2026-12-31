#import "SRHostGate.h"
#import <objc/runtime.h>
#include <string.h>

static const char *SRHostType(const char *type) {
    while (*type && strchr("rnNoORV", *type)) type++;
    return type;
}

static BOOL SRHostObject(const char *type) {
    type = SRHostType(type);
    return type[0] == '@' && type[1] != '?';
}

/* Same object/Class and integer ABI families used by SRRuntime / SRWeChatReader.
 * Inspect declared methods, never forwarding metadata or host getter results. */
static BOOL SRHostMethod(Class type, NSString *name, BOOL classMethod, const char *arguments) {
    Method method = classMethod ? class_getClassMethod(type, NSSelectorFromString(name)) :
                                 class_getInstanceMethod(type, NSSelectorFromString(name));
    if (!method) return NO;
    const char *encoding = method_getTypeEncoding(method);
    if (!encoding) return NO;
    NSMethodSignature *signature = [NSMethodSignature signatureWithObjCTypes:encoding];
    NSUInteger count = strlen(arguments);
    if (!signature || signature.numberOfArguments != count + 2 ||
        !SRHostObject(signature.methodReturnType) ||
        strcmp(SRHostType([signature getArgumentTypeAtIndex:0]), "@") ||
        strcmp(SRHostType([signature getArgumentTypeAtIndex:1]), ":")) return NO;
    for (NSUInteger i = 0; i < count; i++) {
        const char *argument = SRHostType([signature getArgumentTypeAtIndex:i + 2]);
        if (arguments[i] == 'i') {
            if (!argument[0] || argument[1] || !strchr("iIqQlL", argument[0])) return NO;
        } else if (!SRHostObject(argument) && strcmp(argument, "#")) return NO;
    }
    return YES;
}

BOOL SRHostGateAllowsBootstrap(Class (^resolver)(NSString *)) {
    if (!resolver) return NO;
    @try {
        Class center = resolver(@"MMServiceCenter");
        Class manager = resolver(@"CContactMgr");
        Class contact = resolver(@"CContact");
        Class sessions = resolver(@"MMNewSessionMgr");
        if (!center || !manager || !contact || !sessions) return NO;
        return SRHostMethod(center, @"defaultCenter", YES, "") &&
            SRHostMethod(center, @"getService:", NO, "o") &&
            SRHostMethod(manager, @"getSelfContact", NO, "") &&
            SRHostMethod(manager, @"getContactList:contactType:", NO, "ii") &&
            SRHostMethod(manager, @"getContactByName:", NO, "o") &&
            SRHostMethod(contact, @"m_nsUsrName", NO, "") &&
            SRHostMethod(contact, @"m_nsNickName", NO, "") &&
            SRHostMethod(contact, @"m_nsChatRoomMemList", NO, "") &&
            SRHostMethod(sessions, @"GetUserNamesOnSessionList", NO, "");
    } @catch (__unused id exception) {
        return NO;
    }
}
