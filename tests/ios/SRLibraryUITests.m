/* iOS XCTest fixture only: no iOS target exists here yet; not compiled or executed.
 * Future host target must link UI/SRLibraryScreens.m, Core, UIKit and XCTest. */
#import <XCTest/XCTest.h>
#import "UI/SRLibraryScreens.h"
#import "Core/SRStore.h"

@interface SRLibraryUISpyStore : SRStore
@property(nonatomic) NSUInteger reads;
@property(nonatomic) NSUInteger writes;
@property(nonatomic, copy) NSString *seenAccount;
@end
@implementation SRLibraryUISpyStore
- (NSArray *)libraryItemsForAccount:(NSString *)account limit:(__unused NSUInteger)limit offset:(__unused NSUInteger)offset error:(__unused NSError **)error {
    self.reads++; self.seenAccount = account;
    return @[@{@"id":@"item", @"kind":@"text", @"versionCount":@2}];
}
- (NSDictionary *)libraryItem:(__unused NSString *)item account:(NSString *)account error:(__unused NSError **)error {
    self.reads++; self.seenAccount = account;
    return @{@"versions":@[@{@"id":@"version", @"ordinal":@1, @"kind":@"text", @"payload":@{@"text":@"stored text"}}]};
}
- (NSDictionary *)libraryItemSendStats:(__unused NSString *)item account:(__unused NSString *)account error:(__unused NSError **)error { return @{@"lastActivityAt":NSNull.null, @"submitted":@0, @"confirmed":@0, @"failed":@0, @"uncertain":@0}; }
- (NSDictionary *)configurationForAccount:(NSString *)account error:(__unused NSError **)error {
    self.reads++; self.seenAccount = account;
    return @{@"rules":@[], @"minimum":@3, @"maximum":@5};
}
- (NSString *)createLibraryItemForAccount:(__unused NSString *)account kind:(__unused NSString *)kind payload:(__unused NSDictionary *)payload capturedAt:(__unused NSTimeInterval)time error:(__unused NSError **)error { self.writes++; return @"item"; }
@end

@interface SRLibraryUITests : XCTestCase @end
@implementation SRLibraryUITests
- (void)testAccountScopedListReadsWithoutMutation {
    SRLibraryUISpyStore *store = [SRLibraryUISpyStore new];
    UITableViewController *screen = (id)SRLibraryController(store, @"A", ^{ return @"A"; }, ^{});
    [screen loadViewIfNeeded]; [screen viewWillAppear:NO];
    XCTAssertEqualObjects(store.seenAccount, @"A"); XCTAssertEqual(store.writes, 0u);
    XCTAssertEqual([screen.tableView.dataSource tableView:screen.tableView numberOfRowsInSection:0], 1);
    UITableViewCell *cell = [screen.tableView.dataSource tableView:screen.tableView cellForRowAtIndexPath:[NSIndexPath indexPathForRow:0 inSection:0]];
    XCTAssertTrue([cell.textLabel.text containsString:@"2"]);
    XCTAssertTrue([cell.detailTextLabel.text containsString:@"无记录"]);
    XCTAssertTrue([cell.detailTextLabel.text containsString:@"submitted 0"]);
}
- (void)testChangedAccountHidesRowsAndAvoidsReads {
    SRLibraryUISpyStore *store = [SRLibraryUISpyStore new];
    __block NSString *current = @"A";
    UITableViewController *screen = (id)SRLibraryController(store, @"A", ^{ return current; }, ^{});
    [screen loadViewIfNeeded]; [screen viewWillAppear:NO]; NSUInteger reads = store.reads;
    current = @"B"; [screen viewWillAppear:NO];
    XCTAssertEqual(store.reads, reads); XCTAssertEqual(store.writes, 0u);
    UITableViewCell *cell = [screen.tableView.dataSource tableView:screen.tableView cellForRowAtIndexPath:[NSIndexPath indexPathForRow:0 inSection:0]];
    XCTAssertTrue([cell.textLabel.text containsString:@"账号"]);
}
- (void)testVersionSelectionReadsSavedGroupsOnlyAfterSelection {
    SRLibraryUISpyStore *store = [SRLibraryUISpyStore new];
    UITableViewController *root = (id)SRLibraryController(store, @"A", ^{ return @"A"; }, ^{});
    UINavigationController *navigation = [[UINavigationController alloc] initWithRootViewController:root];
    [root loadViewIfNeeded]; [root viewWillAppear:NO];
    [root.tableView.delegate tableView:root.tableView didSelectRowAtIndexPath:[NSIndexPath indexPathForRow:0 inSection:0]];
    UITableViewController *versions = (id)navigation.topViewController;
    [versions loadViewIfNeeded]; [versions viewWillAppear:NO];
    [versions.tableView.delegate tableView:versions.tableView didSelectRowAtIndexPath:[NSIndexPath indexPathForRow:0 inSection:0]];
    UITableViewController *groups = (id)navigation.topViewController;
    [groups loadViewIfNeeded]; [groups viewWillAppear:NO];
    UITableViewCell *cell = [groups.tableView.dataSource tableView:groups.tableView cellForRowAtIndexPath:[NSIndexPath indexPathForRow:0 inSection:0]];
    XCTAssertTrue([cell.textLabel.text containsString:@"暂无目标分组"]); XCTAssertEqual(store.writes, 0u);
}
- (void)testOpenGroupsIsExplicitAndAccountBound {
    SRLibraryUISpyStore *store = [SRLibraryUISpyStore new]; __block NSUInteger opens = 0;
    __block NSString *account = @"A";
    UITableViewController *screen = (id)SRLibraryController(store, @"A", ^{ return account; }, ^{ opens++; });
    [screen loadViewIfNeeded]; [screen viewWillAppear:NO];
    [screen.tableView.delegate tableView:screen.tableView didSelectRowAtIndexPath:[NSIndexPath indexPathForRow:0 inSection:1]];
    XCTAssertEqual(opens, 1u); account = @"B";
    [screen.tableView.delegate tableView:screen.tableView didSelectRowAtIndexPath:[NSIndexPath indexPathForRow:0 inSection:1]];
    XCTAssertEqual(opens, 1u);
}
@end
