#import "SRLibraryScreens.h"
#import "SRNativeStyle.h"
#import "Core/SRStore.h"

static NSString *SRLibraryKindName(id kind) {
    if ([kind isEqual:@"text"]) return @"文本";
    if ([kind isEqual:@"image"]) return @"图片";
    return @"未支持类型";
}

static NSString *SRLibraryStatsDescription(NSDictionary *stats, NSTimeInterval now) {
    if (!stats) return @"发送统计读取失败 · 已提交 — · 已确认送达 — · 失败 — · 未知 —";
    id activity = stats[@"lastActivityAt"];
    NSString *recency = @"无记录";
    if ([activity isKindOfClass:NSNumber.class] && [activity doubleValue] > 0) {
        NSTimeInterval age = now - [activity doubleValue];
        recency = age < 0 ? @"时间待核对" : age <= 24 * 60 * 60 ? @"24小时内" : @"24小时以前";
    }
    return [NSString stringWithFormat:@"最近发送记录：%@\n已提交 %@ · 已确认送达 %@ · 失败 %@ · 未知 %@", recency,
        stats[@"submitted"] ?: @"—", stats[@"confirmed"] ?: @"—", stats[@"failed"] ?: @"—", stats[@"uncertain"] ?: @"—"];
}

@interface SRLibraryScreen : UITableViewController
@property(nonatomic, strong) SRStore *store;
@property(nonatomic, copy) NSString *account;
@property(nonatomic, copy) NSString *(^currentAccount)(void);
@property(nonatomic, copy) void (^openGroups)(void);
@property(nonatomic, copy) NSArray<NSDictionary *> *rows;
@property(nonatomic, copy) NSDictionary *item;
@property(nonatomic, copy) NSDictionary *version;
@property(nonatomic, copy) NSDictionary *configuration;
@property(nonatomic, copy) NSDictionary *sendStats;
@property(nonatomic, copy) NSString *notice;
@property(nonatomic) NSUInteger page;
@property(nonatomic) BOOL hasMore;
@end

@implementation SRLibraryScreen
- (BOOL)verified {
    @try { return self.account.length && self.currentAccount && [self.currentAccount() isEqualToString:self.account]; }
    @catch (__unused NSException *exception) { return NO; }
}
- (void)inform:(NSString *)title message:(NSString *)message {
    UIAlertController *alert = [UIAlertController alertControllerWithTitle:title message:message preferredStyle:UIAlertControllerStyleAlert];
    [alert addAction:[UIAlertAction actionWithTitle:@"知道了" style:UIAlertActionStyleDefault handler:nil]];
    [self presentViewController:alert animated:YES completion:nil];
}
- (BOOL)guardAccount {
    if ([self verified]) return YES;
    self.sendStats = @{}; self.rows = @[]; self.item = nil; self.version = nil; self.configuration = nil;
    self.notice = @"账号已改变或尚未核对，请返回设置重新打开消息库。";
    [self.tableView reloadData];
    return NO;
}
- (void)viewDidLoad {
    [super viewDidLoad]; SRStyleSettingsTable(self);
    self.title = self.version ? @"选择目标分组" : self.item ? @"选择消息版本" : @"用户消息库";
    if (!self.item) self.navigationItem.rightBarButtonItem = [[UIBarButtonItem alloc] initWithTitle:@"保存文本" style:UIBarButtonItemStylePlain target:self action:@selector(saveText)];
    [NSNotificationCenter.defaultCenter addObserver:self selector:@selector(hideContent) name:UIApplicationWillResignActiveNotification object:nil];
    [NSNotificationCenter.defaultCenter addObserver:self selector:@selector(reloadLibrary) name:UIApplicationDidBecomeActiveNotification object:nil];
}
- (void)dealloc { [NSNotificationCenter.defaultCenter removeObserver:self]; }
- (void)viewWillAppear:(BOOL)animated { [super viewWillAppear:animated]; [self reloadLibrary]; }
- (void)hideContent {
    self.rows = @[]; self.configuration = nil; self.sendStats = @{}; self.notice = @"内容已隐藏，返回后重新核对账号。";
    [self.presentedViewController dismissViewControllerAnimated:NO completion:nil];
    [self.tableView reloadData];
}
- (void)reloadLibrary {
    if (![self guardAccount]) return;
    NSError *error = nil; self.notice = nil;
    if (self.version) {
        self.configuration = [self.store configurationForAccount:self.account error:&error];
        self.rows = self.configuration[@"rules"] ?: @[];
        NSDictionary *stats = [self.store libraryItemSendStats:self.item[@"id"] account:self.account error:NULL];
        self.sendStats = stats ? @{self.item[@"id"]:stats} : @{};
    } else if (self.item) {
        NSDictionary *fresh = [self.store libraryItem:self.item[@"id"] account:self.account error:&error];
        self.rows = fresh[@"versions"] ?: @[];
    } else {
        self.rows = [self.store libraryItemsForAccount:self.account limit:50 offset:self.page * 50 error:&error] ?: @[];
        self.hasMore = self.rows.count == 50;
        NSMutableDictionary *stats = [NSMutableDictionary dictionary];
        for (NSDictionary *row in self.rows) {
            NSDictionary *projection = [self.store libraryItemSendStats:row[@"id"] account:self.account error:NULL];
            if (projection) stats[row[@"id"]] = projection;
        }
        self.sendStats = stats;
    }
    if (error) { self.rows = @[]; self.notice = @"读取失败，请返回后重试；未修改已保存数据。"; }
    [self.tableView reloadData];
}
- (SRLibraryScreen *)child {
    SRLibraryScreen *child = [[SRLibraryScreen alloc] initWithStyle:UITableViewStyleInsetGrouped];
    child.store = self.store; child.account = self.account; child.currentAccount = self.currentAccount; child.openGroups = self.openGroups;
    return child;
}
- (NSInteger)numberOfSectionsInTableView:(__unused UITableView *)tableView { return 2; }
- (NSInteger)tableView:(__unused UITableView *)tableView numberOfRowsInSection:(NSInteger)section {
    if (section == 0) return MAX((NSUInteger)1, self.rows.count);
    return (!self.item && !self.version) ? 1 + (self.page > 0) + self.hasMore : 1;
}
- (NSString *)tableView:(__unused UITableView *)tableView titleForHeaderInSection:(NSInteger)section {
    if (section == 1) return @"消息库任务仅冻结，不执行发送";
    return self.version ? @"已保存的群分组" : self.item ? @"不可变消息版本" : @"当前账号的库条目";
}
- (NSString *)tableView:(__unused UITableView *)tableView titleForFooterInSection:(NSInteger)section {
    if (section != 1) return nil;
    NSString *limitation = @"创建转发任务仅保存所选版本、目标及间隔。原生派发尚未接通；此页没有开始或继续发送动作。";
    if (self.version) return [NSString stringWithFormat:@"当前消息全部任务（非所选分组统计）\n%@\n%@", SRLibraryStatsDescription(self.sendStats[self.item[@"id"]], NSDate.date.timeIntervalSince1970), limitation];
    return limitation;
}
- (UITableViewCell *)tableView:(__unused UITableView *)tableView cellForRowAtIndexPath:(NSIndexPath *)path {
    UITableViewCell *cell = [[UITableViewCell alloc] initWithStyle:UITableViewCellStyleSubtitle reuseIdentifier:nil];
    SRStyleSettingsCell(cell); cell.textLabel.numberOfLines = 0; cell.detailTextLabel.numberOfLines = 0;
    if (path.section == 1) {
        if (path.row == 0) { cell.textLabel.text = @"去群分组"; cell.detailTextLabel.text = @"管理已保存的目标分组"; }
        else cell.textLabel.text = (self.page > 0 && path.row == 1) ? @"上一页" : @"下一页";
        cell.accessoryType = UITableViewCellAccessoryDisclosureIndicator; return cell;
    }
    if (!self.rows.count) {
        cell.textLabel.text = self.notice ?: (self.version ? @"暂无目标分组，请点击下方「去群分组」" : self.item ? @"暂无可读取版本" : @"消息库为空，可点击「保存文本」");
        cell.selectionStyle = UITableViewCellSelectionStyleNone; return cell;
    }
    NSDictionary *row = self.rows[path.row];
    if (self.version) {
        cell.textLabel.text = row[@"name"] ?: @"未命名分组";
        NSUInteger count = [row[@"targets"] count];
        cell.detailTextLabel.text = count > 20 ? [NSString stringWithFormat:@"%lu 个目标 · 当前冻结仅支持 1–20 个目标，请去群分组另存小分组", (unsigned long)count] : [NSString stringWithFormat:@"%lu 个目标 · 创建转发任务", (unsigned long)count];
    } else if (self.item) {
        cell.textLabel.text = [NSString stringWithFormat:@"版本 %@ · %@", row[@"ordinal"], SRLibraryKindName(row[@"kind"])];
        cell.detailTextLabel.text = [row[@"kind"] isEqual:@"text"] ? row[@"payload"][@"text"] : [row[@"kind"] isEqual:@"image"] ? @"已保存图片版本（不读取宿主媒体）" : @"此类型未开放创建任务";
    } else {
        cell.textLabel.text = [NSString stringWithFormat:@"%@ · %@ 个版本", [NSString stringWithFormat:@"%@条目", SRLibraryKindName(row[@"kind"])], row[@"versionCount"]];
        cell.detailTextLabel.text = SRLibraryStatsDescription(self.sendStats[row[@"id"]], NSDate.date.timeIntervalSince1970);
    }
    cell.accessoryType = UITableViewCellAccessoryDisclosureIndicator;
    return cell;
}
- (void)tableView:(UITableView *)tableView didSelectRowAtIndexPath:(NSIndexPath *)path {
    [tableView deselectRowAtIndexPath:path animated:YES];
    if (![self guardAccount]) return;
    if (path.section == 1) {
        if (path.row == 0) { if (self.openGroups) self.openGroups(); }
        else { if (self.page > 0 && path.row == 1) self.page--; else self.page++; [self reloadLibrary]; }
        return;
    }
    if ((NSUInteger)path.row >= self.rows.count) return;
    NSDictionary *row = self.rows[path.row];
    if (self.version) { [self confirmRule:row]; return; }
    SRLibraryScreen *child = [self child];
    child.item = self.item ?: row;
    if (self.item) {
        if (![@[@"text", @"image"] containsObject:row[@"kind"]]) { [self inform:@"未支持类型" message:@"此版本未开放创建任务。"]; return; }
        child.version = row;
    }
    [self.navigationController pushViewController:child animated:YES];
}
- (void)confirmRule:(NSDictionary *)rule {
    if (![self guardAccount]) return;
    NSMutableArray<NSString *> *targets = [NSMutableArray array];
    for (NSDictionary *target in rule[@"targets"]) {
        NSString *identifier = target[@"id"];
        if ([identifier isKindOfClass:NSString.class] && identifier.length) [targets addObject:identifier];
    }
    if (!targets.count) { [self inform:@"分组没有目标" message:@"请先去群分组保存目标。未创建任务。"]; return; }
    if (targets.count > 20) { [self inform:@"目标数量超过当前任务上限" message:@"当前库任务仅支持 1–20 个目标。此分组保持原样，请去群分组另存小分组；未截断目标，未创建任务。"]; return; }
    NSString *account = [self.account copy], *itemID = [self.item[@"id"] copy], *versionID = [self.version[@"id"] copy];
    NSString *confirmationID = NSUUID.UUID.UUIDString;
    NSArray *frozenTargets = [targets copy];
    NSDictionary *savedConfiguration = [self.configuration copy];
    double minimum = [savedConfiguration[@"minimum"] doubleValue], maximum = [savedConfiguration[@"maximum"] doubleValue];
    UIAlertController *alert = [UIAlertController alertControllerWithTitle:@"创建转发任务" message:[NSString stringWithFormat:@"冻结所选版本与 %lu 个目标，间隔 %.0f–%.0f 秒。仅创建任务，不发送消息。", (unsigned long)targets.count, minimum, maximum] preferredStyle:UIAlertControllerStyleAlert];
    [alert addAction:[UIAlertAction actionWithTitle:@"取消" style:UIAlertActionStyleCancel handler:nil]];
    __weak typeof(self) weakSelf = self;
    [alert addAction:[UIAlertAction actionWithTitle:@"创建转发任务" style:UIAlertActionStyleDefault handler:^(__unused UIAlertAction *action) {
        SRLibraryScreen *screen = weakSelf;
        if (!screen || ![screen guardAccount] || ![screen.account isEqual:account]) return;
        NSError *error = nil;
        NSDictionary *current = [screen.store configurationForAccount:account error:&error];
        if (!current || ![current isEqual:savedConfiguration]) { [screen inform:@"分组设置已变化" message:@"请重新选择目标分组。未创建任务。"]; [screen reloadLibrary]; return; }
        NSDictionary *entry = [screen.store libraryItem:itemID account:account error:&error];
        BOOL versionExists = NO;
        for (NSDictionary *version in entry[@"versions"]) if ([version[@"id"] isEqual:versionID]) versionExists = YES;
        if (!entry || !versionExists) { [screen inform:@"版本已不可用" message:@"请返回消息库重新选择。未创建任务。"]; return; }
        NSString *task = [screen.store createLibraryTaskForAccount:account item:itemID version:versionID confirmationID:confirmationID targets:frozenTargets minimum:minimum maximum:maximum error:&error];
        [screen inform:task ? @"任务已创建（未发送）" : @"任务创建失败" message:task ? @"版本和目标已冻结。原生派发尚未接通，没有消息被此操作提交发送。" : @"请检查已保存的版本、分组和间隔后重试。"];
    }]];
    [self presentViewController:alert animated:YES completion:nil];
}
- (void)saveText {
    if (![self guardAccount]) return;
    NSString *account = [self.account copy];
    UIAlertController *alert = [UIAlertController alertControllerWithTitle:@"保存文本到消息库" message:@"仅保存内容，不创建转发任务。" preferredStyle:UIAlertControllerStyleAlert];
    [alert addTextFieldWithConfigurationHandler:^(UITextField *field) { field.placeholder = @"输入文本"; }];
    [alert addAction:[UIAlertAction actionWithTitle:@"取消" style:UIAlertActionStyleCancel handler:nil]];
    __weak typeof(self) weakSelf = self;
    __weak UIAlertController *weakAlert = alert;
    [alert addAction:[UIAlertAction actionWithTitle:@"保存文本" style:UIAlertActionStyleDefault handler:^(__unused UIAlertAction *action) {
        SRLibraryScreen *screen = weakSelf;
        if (!screen || ![screen guardAccount] || ![screen.account isEqual:account]) return;
        NSString *text = weakAlert.textFields.firstObject.text ?: @"";
        NSError *error = nil;
        NSString *item = [screen.store createLibraryItemForAccount:account kind:@"text" payload:@{@"text":text} capturedAt:NSDate.date.timeIntervalSince1970 error:&error];
        if (!item) [screen inform:@"保存失败" message:@"请输入有效文本后重试。"];
        else { screen.page = 0; [screen reloadLibrary]; }
    }]];
    [self presentViewController:alert animated:YES completion:nil];
}
@end

UIViewController *SRLibraryController(SRStore *store, NSString *account, NSString *(^currentAccount)(void), void (^openGroups)(void)) {
    SRLibraryScreen *screen = [[SRLibraryScreen alloc] initWithStyle:UITableViewStyleInsetGrouped];
    screen.store = store; screen.account = account; screen.currentAccount = currentAccount; screen.openGroups = openGroups;
    return screen;
}
